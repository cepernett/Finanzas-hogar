# Notas de entrega

- Arquitectura modular con un archivo por módulo.
- `app.py` genérico.
- Sin versión general dentro de la aplicación.
- Carga documental simplificada con columna Procesar.
- Fecha parcial utiliza el año indicado.
- WhatsApp simple y compras detalladas editables.
- Duplicados de compra con reemplazo o ID nuevo.
- Centro de revisión simplificado.
- Normalización con selección.
- Mantenimiento con carga de perfil nuevo.


## Correccion de contratos internos
- `ocr_service.extract()` devuelve exclusivamente una lista de diccionarios.
- `cargar_documentos` usa `extend()` y valida el tipo de cada registro.
- Los renderizadores documentales usan el alias `render_document` para evitar colisionar con `render()` de los modulos.
- Se agregaron pruebas de contrato entre modulos y servicios.


## Corrección de aprobación documental
- Convierte correctamente valores como `$29.900,00`.
- Reconoce separadores colombianos e internacionales, símbolos monetarios y signo final.
- Ya no descarta silenciosamente filas con error.
- Muestra fila, campo, valor original y motivo de rechazo.
- Reconoce campos de valor de movimientos, facturas y colillas.

- Análisis visible con saldos iniciales y gráficos en todas las pestañas.
- Compras pendientes visibles en Centro de revisión.
- Propietarios y entidades derivados desde cuentas.
- Plantilla y ejemplo anual simulado de exportación incluidos.

- Tablas del análisis financiero editables con guardado y recarga automática.
- Entidad y cuenta admiten selección o escritura manual.
- Colillas: entidad de origen y cuenta bancaria de destino separadas.
- Clasificación de ingresos por salario, bonos, beneficios, prima, dividendos, comisiones e intereses.
- Exportación dinámica y tolerante a archivos estáticos faltantes.

- Restaurado nuevamente el cargador de Balance.xlsx en Presupuesto.
- Se incluye prueba funcional que analiza el Balance.xlsx incorporado y exige al menos 30 rubros y 30 activos.

## Reinicio y recuperación de datos
- Nueva pestaña en Configuración inicial con reinicio operativo, financiero, manual o total.
- Doble confirmación mediante casilla, frase exacta y confirmación final.
- Copia SQLite automática validada antes de eliminar datos.
- Descarga y restauración protegida de copias.
- El reinicio no modifica el ambiente virtual, perfiles, prompts ni código.

## Actualización y conciliación de saldos
- Puntos de control históricos para cuentas, tarjetas e inversiones.
- Captura multicuenta con fecha, hora, tipo de corte, fuente y calidad.
- El último saldo confirmado actúa como ancla; los movimientos anteriores reconstruyen historia y no se reaplican.
- Orden manual para movimientos del mismo día: incluido, posterior o pendiente.
- Diferencias monetarias y porcentuales persistentes, con estado, causa y resolución.
- Indicadores de diferencia neta, absoluta y evolución mensual.

## Compatibilidad de pruebas de respaldo en Windows
- Las conexiones SQLite del servicio de respaldo ahora se cierran explícitamente.
- La prueba de reinicio tolera bloqueos transitorios del sistema, antivirus o indexador durante la limpieza de archivos temporales.
- La corrección evita que un respaldo temporal abierto detenga la instalación en Python 3.13 sobre Windows.

## Corrección integral de bloqueo SQLite en Windows
- Se corrigió la causa raíz: el contexto nativo de sqlite3 confirma o revierte transacciones, pero no cierra la conexión.
- Todas las operaciones del servicio central de base de datos usan ahora un administrador que confirma, revierte y cierra explícitamente.
- Las dos pruebas de conciliación aceptan bloqueos transitorios durante la limpieza, como protección secundaria.
