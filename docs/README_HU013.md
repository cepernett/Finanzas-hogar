# HU-013: aislamiento de pruebas automatizadas

La entrega se instala sobre un clon Git limpio de `cepernett/Finanzas-hogar`, rama `feature/HU-013-aislamiento-pruebas` ya creada desde `origin/main`.

1. Extraer **el contenido** del ZIP en la carpeta raiz del proyecto (donde esta `.git`). No crear una subcarpeta adicional.
2. Verificar que no hay cambios locales pendientes y que existe el entorno Python previamente configurado.
3. Ejecutar `APLICAR_HU013_Y_GIT.bat` con doble clic.
4. El instalador comprueba `feature/HU-013-aislamiento-pruebas`, adapta configuracion y ejecutor, corre todas las pruebas en bases temporales independientes, genera `resultado_pruebas_actual.txt`, crea commit y hace `git push` de la rama solo si todas las pruebas pasan.
5. **No fusiona `main`**. Revisar resultados y aprobar la rama antes de fusionar.

## Protecciones
- `FHL_TEST_MODE=1` exige `FHL_DB_PATH` y `FHL_TEST_ROOT` bajo un directorio temporal dedicado.
- Cada prueba se ejecuta en proceso nuevo y base SQLite distinta.
- El ejecutor compara huellas SHA-256 de `finanzas.db` y auxiliares antes y despues.
- El instalador reutiliza el Python existente, sin reinstalar dependencias ni migrar SQLite.

## Limitaciones
- El TXT contiene codigo pero no los binarios de prueba, de modo que la regresion completa debe ejecutarse en el equipo del usuario.
- La huella SHA-256 detecta modificaciones, no las impide por si sola; la barrera principal es el aislamiento de rutas.
- Pruebas que accedan a rutas de produccion codificadas manualmente requieren revisiones adicionales; ante cualquier cambio detectado se detiene la suite.
- Si la prueba falla, la rama local queda para diagnostico, sin commit ni push.
