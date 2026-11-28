from services.database import catalogs,read
def context():
 people=catalogs('persona');payments=catalogs('medio_pago');cats=catalogs('categoria')
 m=read('movimientos')
 if not m.empty:
  people=sorted(set(people)|set(m.propietario.dropna().astype(str)));payments=sorted(set(payments)|set(m.cuenta.dropna().astype(str)));cats=sorted(set(cats)|set(m.categoria.dropna().astype(str)))
 return {'people':people,'payments':payments,'categories':cats}
def invoice_prompt(template):
 c=context();return template.replace('{{PERSONAS}}','\n'.join('- '+x for x in c['people']) or '- Sin registros').replace('{{MEDIOS_PAGO}}','\n'.join('- '+x for x in c['payments']) or '- Sin registros').replace('{{CATEGORIAS}}','\n'.join('- '+x for x in c['categories']) or '- Sin registros')
