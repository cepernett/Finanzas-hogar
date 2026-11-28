from io import BytesIO
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from services.database import read
from services.financial_service import balances, budget_tracking

BLUE='1F4E78'
CURRENCY='$#,##0;[Red]($#,##0);-'

def _write(ws, headers, rows):
    ws.append(headers)
    for row in rows:
        ws.append(list(row))
    ws.freeze_panes='A2';ws.sheet_view.showGridLines=False
    for cell in ws[1]:
        cell.fill=PatternFill('solid',fgColor=BLUE);cell.font=Font(color='FFFFFF',bold=True);cell.alignment=Alignment(horizontal='center')
    for col in range(1,ws.max_column+1):
        width=max([len(str(ws.cell(r,col).value or '')) for r in range(1,min(ws.max_row,150)+1)]+[10])
        ws.column_dimensions[get_column_letter(col)].width=min(width+2,35)
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            if isinstance(cell.value,(int,float)):cell.number_format=CURRENCY

def _df(ws, data):
    if data is None or data.empty:
        _write(ws,['Sin datos'],[])
    else:
        _write(ws,list(data.columns),data.itertuples(index=False,name=None))

def generate_export():
    movements=read('movimientos');purchases=read('compras');items=read('compra_items');assets=read('activos_apertura');liabilities=read('pasivos_apertura');accounts=balances();investments=read('inversiones');budget=budget_tracking()
    wb=Workbook();summary=wb.active;summary.title='Resumen'
    asset_total=float(assets.valor.sum()) if not assets.empty else 0;liability_total=float(liabilities.valor.sum()) if not liabilities.empty else 0
    confirmed=movements[movements.estado.isin(['confirmado','conciliado'])] if not movements.empty else movements
    income=float(confirmed.loc[confirmed.valor>0,'valor'].sum()) if not confirmed.empty else 0;expense=float(-confirmed.loc[(confirmed.valor<0)&(~confirmed.tipo.isin(['transferencia','pago_compra'])),'valor'].sum()) if not confirmed.empty else 0
    _write(summary,['Indicador','Valor'],[['Activos',asset_total],['Pasivos',liability_total],['Patrimonio',asset_total-liability_total],['Ingresos',income],['Gastos',expense],['Ahorro',income-expense]])
    dashboard=wb.create_sheet('Dashboard');_write(dashboard,['Indicador','Valor'],[['Patrimonio',asset_total-liability_total],['Ingresos',income],['Gastos',expense],['Ahorro',income-expense]])
    pie=PieChart();pie.title='Resumen financiero';pie.add_data(Reference(summary,min_col=2,min_row=2,max_row=4));pie.set_categories(Reference(summary,min_col=1,min_row=2,max_row=4));dashboard.add_chart(pie,'D2')
    balance=wb.create_sheet('Balance');_write(balance,['Concepto','Valor'],[['Activos',asset_total],['Pasivos',liability_total],['Patrimonio',asset_total-liability_total]])
    _df(wb.create_sheet('Activos'),assets);_df(wb.create_sheet('Pasivos'),liabilities);_df(wb.create_sheet('Cuentas'),accounts);_df(wb.create_sheet('Inversiones'),investments);_df(wb.create_sheet('Presupuesto'),read('presupuestos'));_df(wb.create_sheet('Presupuesto_vs_Real'),budget);_df(wb.create_sheet('Movimientos'),movements);_df(wb.create_sheet('Compras'),purchases);_df(wb.create_sheet('Detalle_Productos'),items)
    food=items.groupby('categoria',as_index=False).total_linea.sum() if not items.empty else pd.DataFrame()
    report=wb.create_sheet('Informe_Alimentación');_df(report,food)
    if not food.empty:
        chart=BarChart();chart.title='Gasto por categoría';chart.add_data(Reference(report,min_col=2,min_row=1,max_row=report.max_row),titles_from_data=True);chart.set_categories(Reference(report,min_col=1,min_row=2,max_row=report.max_row));report.add_chart(chart,'D2')
    pending=movements[~movements.estado.isin(['confirmado','conciliado'])] if not movements.empty else movements;_df(wb.create_sheet('Pendientes'),pending)
    buffer=BytesIO();wb.save(buffer);return buffer.getvalue()
