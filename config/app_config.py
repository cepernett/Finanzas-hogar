from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
DOCS=BASE/'docs';PROFILES=BASE/'profiles';DB=BASE/'database'/'finanzas.db';OUTPUT=BASE/'data'/'salida'
APP_TITLE='Finanzas Familiares'
MODULES=['Análisis financiero','Configuración financiera','Cargar documentos','Registrar por WhatsApp','Centro de revisión','Compras y productos','Conciliar compra y pago','Normalizar productos','Presupuesto','Movimientos','Inversiones','Mantenimiento de perfiles','Historial','Exportar','Configuración inicial','Actualización y conciliación de saldos','Flujo de caja y previsión','Comparador de precios','Comparar versiones']
