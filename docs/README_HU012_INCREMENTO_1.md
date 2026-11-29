# HU-012 - Incremento 1: dominio monetario y migracion aditiva

## Incluye
- `Currency`, `Money`, `ExchangeRate` y políticas de redondeo con `Decimal`.
- Servicio de conversión que conserva importe original, tasa, fecha y fuente.
- Migración SQLite aditiva, idempotente y con respaldo previo.
- Tablas v2 para tasas, importes de movimientos, observaciones de saldo, casos de conciliación y auditoría.
- Dos pruebas nuevas. La línea base esperada pasa de 12 a 14 pruebas.
- `EJECUTAR_PRUEBAS_FHL.bat` para ejecutar automáticamente todos los `tests/test_*.py`.

## Decisiones
- No se modifica todavía ninguna tabla existente.
- No se convierte automáticamente información histórica.
- Los importes se persisten inicialmente como texto decimal exacto en las tablas v2.
- La migración real solo se aplica cuando el usuario ejecuta explícitamente el comando.

## Aplicación
1. Extraer el ZIP en la raíz de `Finanzas_Familiares`, permitiendo combinar carpetas.
2. Ejecutar `EJECUTAR_PRUEBAS_FHL.bat`. Se esperan 14 aprobadas y 0 fallidas.
3. Antes de migrar datos reales, confirmar que existe `database/finanzas.db` y que la aplicación está cerrada.
4. Aplicar la migración con:
   `"%LOCALAPPDATA%\FinanzasFamiliares\venv\Scripts\python.exe" migrations\001_hu012_multicurrency.py`
5. Ejecutar otra vez `EJECUTAR_PRUEBAS_FHL.bat`.
6. Revisar `git status` y realizar el commit solo si las 14 pruebas aprueban.

## Reversión
La migración crea un respaldo con nombre `finanzas_antes_001_hu012_multicurrency_FECHA.db`. No elimina tablas anteriores. Si la ejecución falla, no reemplazar la base manualmente; conservar el informe y reportar el error.
