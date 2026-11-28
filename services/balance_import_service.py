import pandas as pd
from openpyxl import load_workbook
from services.database import replace

FREQUENCIES = {'Mensual','Bimensual','Trimestral','Semestral','Anual','Diaria'}
MAPPING = {
 'Salario':('Ingresos','Salario'),'Bonos Carlos':('Ingresos','Bonos'),'Estudio no formal':('Educación','Estudio no formal'),'Tarjeta Pluxee':('Ingresos','Beneficios laborales'),'Otros':('Ingresos','Otros ingresos'),
 'Gimnasio':('Salud y bienestar','Gimnasio'),'Parqueadero':('Vivienda y hogar','Parqueadero'),'Servicios':('Vivienda y hogar','Servicios públicos'),'Arriendo':('Vivienda y hogar','Arriendo'),'Aseo Personal':('Salud y bienestar','Cuidado personal'),'Teléfono':('Vivienda y hogar','Telefonía'),'Internet':('Vivienda y hogar','Internet'),'Suscripciones':('Vivienda y hogar','Suscripciones'),'Otros(gastos personales)':('Familia y personales','Gastos personales'),
 'Mercado':('Alimentación','Mercado'),'Comidas por fuera':('Alimentación','Comidas por fuera'),'Otro(aseo)':('Vivienda y hogar','Aseo del hogar'),'Viajes':('Entretenimiento','Viajes'),'Diversión':('Entretenimiento','Diversión'),'Barranquilla':('Entretenimiento','Viaje a Barranquilla'),'Cursos':('Educación','Cursos'),
 'Gasolina':('Transporte','Gasolina'),'Taxi/Uber/Transporte publico':('Transporte','Taxi y transporte público'),'Mantenimientos carro':('Transporte','Mantenimiento del vehículo'),'Seguro carro':('Transporte','Seguro del vehículo'),'Soat+ derechos de transito':('Transporte','SOAT y derechos'),
 'Papás':('Familia y personales','Papás'),'Pagos Médico':('Salud y bienestar','Pagos médicos'),'Seguridad social':('Salud y bienestar','Seguridad social'),'Salud':('Salud y bienestar','Salud'),'Declaración de renta':('Impuestos','Declaración de renta'),'Impuestos':('Impuestos','Otros impuestos'),'Entretenimiento':('Entretenimiento','Otros entretenimientos'),'Otros (regalos, ropa)':('Familia y personales','Regalos y ropa'),
 'Crédito Hipotecario':('Créditos y deudas','Hipoteca'),'Crédito Auto':('Créditos y deudas','Crédito de vehículo'),'Tarjeta de Crédito':('Créditos y deudas','Tarjeta de crédito'),'Otro':('Créditos y deudas','Otros créditos'),'Ahorro':('Ahorro','Ahorro programado')}
BLOCKS=[('Ingreso','Ingresos',2,None,4,5,6,7),('Gasto','Gastos',9,11,12,13,14,15),('Gasto','Créditos y deudas',17,19,20,21,22,23)]

def num(v):
 try:return float(v)
 except:return 0.0

def analyse(path):
 wb=load_workbook(path,data_only=True)
 if 'Presupuesto' not in wb.sheetnames:raise ValueError('El archivo debe contener una hoja llamada Presupuesto.')
 ws=wb['Presupuesto'];rows=[]
 for kind,group,lcol,ecol,fcol,mcol,moncol,acol in BLOCKS:
  for r in range(1,ws.max_row+1):
   label=ws.cell(r,lcol).value;freq=ws.cell(r,fcol).value
   if not label or str(freq) not in FREQUENCIES:continue
   label=str(label).strip()
   if label.startswith('¿') or label in ('Total','Total General'):continue
   cat,sub=MAPPING.get(label,(group,label));rows.append({'tipo':kind,'grupo':group,'rubro':label,'esencialidad':str(ws.cell(r,ecol).value or '') if ecol else '','frecuencia':str(freq),'monto':num(ws.cell(r,mcol).value),'presupuesto_mensual':num(ws.cell(r,moncol).value),'presupuesto_anual':num(ws.cell(r,acol).value),'categoria':cat,'subcategoria':sub,'vigencia':'Actual'})
 for r in range(1,ws.max_row+1):
  if ws.cell(r,2).value=='Ahorro' and str(ws.cell(r,4).value) in FREQUENCIES:rows.append({'tipo':'Ahorro','grupo':'Ahorro','rubro':'Ahorro','esencialidad':'','frecuencia':str(ws.cell(r,4).value),'monto':num(ws.cell(r,5).value),'presupuesto_mensual':num(ws.cell(r,6).value),'presupuesto_anual':num(ws.cell(r,7).value),'categoria':'Ahorro','subcategoria':'Ahorro programado','vigencia':'Actual'})
 budget=pd.DataFrame(rows).drop_duplicates(subset=['tipo','rubro','presupuesto_mensual'])
 assets=[]
 if 'Activos' in wb.sheetnames:
  wa=wb['Activos']
  for category,lcol,vcol in [('Artículos personales',1,2),('Activos grandes e inmovilizados',4,5),('Activos líquidos',7,8)]:
   for r in range(6,56):
    name=wa.cell(r,lcol).value
    if name and str(name).strip()!='Total':assets.append({'nombre':str(name).strip(),'categoria':category,'valor':num(wa.cell(r,vcol).value),'destino':'Activo','entidad':'','propietario':''})
 return budget,pd.DataFrame(assets)

def save(budget,assets):
 replace('presupuestos',budget)
 if assets is not None and not assets.empty:replace('activos_apertura',assets)
