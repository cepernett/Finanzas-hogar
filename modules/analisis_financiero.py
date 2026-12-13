import pandas as pd
import streamlit as st
import plotly.express as px
from services.database import read, replace
from services.financial_service import balances, budget_tracking


def editable_table(table, data, key, label='Guardar cambios'):
    edited = pd.DataFrame(st.data_editor(data, use_container_width=True, num_rows='dynamic', key=key))
    if st.button(label, key='save_'+key):
        replace(table, edited)
        st.success('Cambios guardados. Los indicadores y gráficos se actualizarán con la información modificada.')
        st.rerun()
    return edited


def account_balances_for_chart(accounts):
    """BUG-001: normaliza saldos mixtos y entrega formato largo a Plotly."""
    required = ["nombre", "saldo_inicial", "saldo_calculado"]
    if accounts is None or accounts.empty or any(col not in accounts.columns for col in required):
        return pd.DataFrame(columns=["nombre", "tipo_saldo", "valor"])
    clean = accounts[required].copy()
    clean["nombre"] = clean["nombre"].fillna("Cuenta sin nombre").astype(str)
    for column in ["saldo_inicial", "saldo_calculado"]:
        clean[column] = pd.to_numeric(clean[column], errors="coerce").fillna(0.0).astype("float64")
    return clean.melt(id_vars="nombre", value_vars=["saldo_inicial", "saldo_calculado"],
                      var_name="tipo_saldo", value_name="valor")


def render():
    movements = read('movimientos')
    investments = read('inversiones')
    purchases = read('compras')
    items = read('compra_items')
    assets = read('activos_apertura')
    liabilities = read('pasivos_apertura')
    accounts = balances()
    budget = budget_tracking()
    tabs = st.tabs(['Resumen financiero','Saldos y patrimonio','Compras y productos','Inversiones','Presupuesto vs. real','Pendientes'])
    confirmed = movements[movements.estado.isin(['confirmado','conciliado'])] if not movements.empty else movements
    income = confirmed.loc[confirmed.valor > 0,'valor'].sum() if not confirmed.empty else 0
    expense = -confirmed.loc[(confirmed.valor < 0) & (~confirmed.tipo.isin(['transferencia','pago_compra'])),'valor'].sum() if not confirmed.empty else 0
    asset_total = assets.valor.sum() if not assets.empty else 0
    liability_total = liabilities.valor.sum() if not liabilities.empty else 0
    initial = accounts.saldo_inicial.sum() if not accounts.empty else 0

    with tabs[0]:
        cards = st.columns(5)
        cards[0].metric('Patrimonio inicial',f'${asset_total-liability_total:,.0f}')
        cards[1].metric('Saldos iniciales',f'${initial:,.0f}')
        cards[2].metric('Ingresos',f'${income:,.0f}')
        cards[3].metric('Gastos',f'${expense:,.0f}')
        cards[4].metric('Ahorro real',f'${income-expense:,.0f}')
        a,b=st.columns(2)
        with a:
            if not assets.empty: st.plotly_chart(px.pie(assets.groupby('categoria',as_index=False).valor.sum(),names='categoria',values='valor',hole=.4,title='Composición del patrimonio'),use_container_width=True)
            elif not accounts.empty: st.plotly_chart(px.pie(accounts,names='nombre',values='saldo_inicial',hole=.4,title='Saldos iniciales por cuenta'),use_container_width=True)
            else: st.info('Registre cuentas o activos iniciales.')
        with b:
            if not confirmed.empty:
                monthly=confirmed.copy();monthly['mes']=pd.to_datetime(monthly.fecha_normalizada,errors='coerce').dt.to_period('M').astype(str)
                st.plotly_chart(px.bar(monthly.groupby(['mes','tipo'],as_index=False).valor.sum(),x='mes',y='valor',color='tipo',barmode='group',title='Ingresos y gastos mensuales'),use_container_width=True)
            else: st.plotly_chart(px.bar(pd.DataFrame({'concepto':['Saldo inicial'],'valor':[initial]}),x='concepto',y='valor',title='Base financiera disponible'),use_container_width=True)
        st.subheader('Movimientos confirmados editables')
        editable_table('movimientos', movements, 'summary_movements')

    with tabs[1]:
        a,b=st.columns(2)
        with a:
            account_chart = account_balances_for_chart(accounts)
            if not account_chart.empty:
                st.plotly_chart(px.bar(
                    account_chart, x='nombre', y='valor', color='tipo_saldo',
                    barmode='group', title='Saldo inicial vs. calculado',
                    labels={'nombre':'Cuenta','valor':'Saldo','tipo_saldo':'Tipo de saldo'}
                ), use_container_width=True)
            else: st.info('Registre cuentas y saldos.')
        with b:
            if not assets.empty: st.plotly_chart(px.bar(assets.groupby('destino',as_index=False).valor.sum(),x='destino',y='valor',title='Activos por destino'),use_container_width=True)
        st.subheader('Cuentas editables')
        editable_table('cuentas', read('cuentas'), 'analysis_accounts')
        st.subheader('Activos editables')
        editable_table('activos_apertura', assets, 'analysis_assets')
        st.subheader('Pasivos editables')
        editable_table('pasivos_apertura', liabilities, 'analysis_liabilities')

    with tabs[2]:
        if not items.empty:
            joined=items.merge(purchases[['id','fecha','comercio']],left_on='compra_id',right_on='id',how='left')
            a,b=st.columns(2)
            with a: st.plotly_chart(px.bar(joined.groupby('categoria',as_index=False).total_linea.sum(),x='total_linea',y='categoria',orientation='h',title='Compras por categoría'),use_container_width=True)
            with b: st.plotly_chart(px.pie(joined.groupby('comercio',as_index=False).total_linea.sum(),names='comercio',values='total_linea',hole=.4,title='Compras por comercio'),use_container_width=True)
        else: st.info('Registre una compra detallada para visualizar productos y comercios.')
        st.subheader('Compras editables')
        editable_table('compras', purchases, 'analysis_purchases')
        st.subheader('Productos editables')
        editable_table('compra_items', items, 'analysis_items')

    with tabs[3]:
        if not investments.empty:
            a,b=st.columns(2)
            with a: st.plotly_chart(px.bar(investments,x='portafolio',y='saldo_nuevo',title='Saldo por inversión'),use_container_width=True)
            with b: st.plotly_chart(px.pie(investments,names='portafolio',values='saldo_nuevo',hole=.4,title='Distribución del portafolio'),use_container_width=True)
        else: st.info('Registre inversiones iniciales.')
        editable_table('inversiones', investments, 'analysis_investments')

    with tabs[4]:
        if not budget.empty:
            a,b=st.columns(2)
            with a: st.plotly_chart(px.bar(budget[budget.tipo=='Gasto'],x='rubro',y=['presupuesto_mensual','ejecutado'],barmode='group',title='Gastos: presupuesto vs. real'),use_container_width=True)
            with b: st.plotly_chart(px.bar(budget[budget.tipo=='Ingreso'],x='rubro',y=['presupuesto_mensual','ejecutado'],barmode='group',title='Ingresos: esperado vs. real'),use_container_width=True)
        else: st.info('Importe o registre un presupuesto.')
        editable_table('presupuestos', read('presupuestos'), 'analysis_budget')

    with tabs[5]:
        pending=movements[~movements.estado.isin(['confirmado','conciliado'])] if not movements.empty else movements
        a,b=st.columns(2)
        with a:
            if not pending.empty: st.plotly_chart(px.pie(pending.groupby('estado',as_index=False).valor.count(),names='estado',values='valor',title='Pendientes por estado'),use_container_width=True)
            else: st.info('No hay movimientos pendientes.')
        with b:
            if not purchases.empty: st.plotly_chart(px.bar(purchases.groupby('estado',as_index=False).total_factura.sum(),x='estado',y='total_factura',title='Compras por estado'),use_container_width=True)
        editable_table('movimientos', movements, 'analysis_pending_movements')

