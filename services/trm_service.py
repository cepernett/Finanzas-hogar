import requests,pandas as pd
from services.database import read,append
API='https://www.datos.gov.co/resource/ceyp-9c7c.json'
def consult(fecha):
 params={'$select':'valor,vigenciadesde,vigenciahasta','$where':f"vigenciadesde <= '{fecha}T23:59:59.000'",'$order':'vigenciadesde DESC','$limit':1}
 r=requests.get(API,params=params,timeout=20);r.raise_for_status();data=r.json()
 if not data:raise ValueError('No se encontró TRM para la fecha.')
 return float(data[0]['valor']),data[0]
def save(fecha,tasa,fuente='Datos Abiertos Colombia',tipo='TRM oficial',obs=''):
 d=pd.DataFrame([{'fecha':str(fecha),'moneda_origen':'USD','moneda_destino':'COP','tasa':float(tasa),'fuente':fuente,'tipo_tasa':tipo,'observaciones':obs}]);append('tasas_cambio',d);return d
