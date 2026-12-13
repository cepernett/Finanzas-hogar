# Integración segura HU-012 + BUG-001 sobre HU-013

**Objetivo:** integrar el núcleo financiero multimoneda HU-012 y las correcciones BUG-001 sin perder el aislamiento de pruebas HU-013.

## Uso (Windows)
1. Conservar el `stash` llamado `RESPALDO_PRE_HU013_20261212`. **No ejecutar `stash pop` ni `stash drop`.**
2. Estar en la rama `feature/HU-013-aislamiento-pruebas`, sincronizada con GitHub.
3. Extraer los archivos del ZIP en la carpeta principal del repositorio, junto a `app.py`.
4. Hacer doble clic en `INTEGRAR_HU012_BUG001.bat`.
5. Consultar `resultado_integracion_HU012_BUG001.txt` y la pantalla. Ante `[ERROR]`, no repetir el ejecutable; compartir el informe.

## Comportamiento
- Localiza el respaldo por su etiqueta, sin restaurarlo ni eliminarlo.
- Crea una carpeta de trabajo independiente y una rama `feature/integracion-HU012-BUG001-HU013`.
- Fusiona la rama HU-012 y recupera **solo** los cambios seleccionados de BUG-001 y del incremento 2 desde el stash.
- Conserva la configuración y el ejecutor de HU-013.
- Ejecuta las pruebas con bases SQLite temporales. Solo si aprueban todas, registra commit y publica la rama.
- No modifica `main`, no fusiona automáticamente a `main`, no ejecuta migraciones ni manipula las bases SQLite reales.

## Limitaciones y decisiones
- Se detiene ante conflictos, archivos inesperados, diferencias con GitHub o pruebas fallidas. No resuelve conflictos automáticamente ni fuerza un push.
- Si se detiene tras crear el worktree, conserva el área de integración para diagnóstico; no borra trabajo ni repite cambios.
- La migración 002 sigue pendiente de aprobación y validación funcional.
- Se exige validación manual de la aplicación antes de integrar en `main`.
- No se incluyen archivos `.db`, respaldos ni exportaciones con datos personales.
