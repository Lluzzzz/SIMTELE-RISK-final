# SIMTELE-RISK · Integración final y verificación reproducible

## Correspondencia con la consigna

| Requisito | Evidencia |
|---|---|
| 4 casos, escenarios NORMAL / ESTRÉS / MAL CONDICIONADO | `integracion.js`, `experimentos_integrados.json`, panel de comparación integral |
| Jacobi, Gauss-Seidel, LU y gradiente conjugado | `motor-web.js`, `laboratorio-final.js`; calibración de deterioro y sensores; referencias Thomas/Cholesky; matrices SPD 4×4 |
| Lagrange, Newton por diferencias divididas, spline natural | `integracion.js`; mismos nodos, puntos excluidos, RMSE y máximo error, perturbaciones; calibración complementaria y datos propios |
| Bisección, Newton-Raphson, secante | Detención, umbral de deterioro y cruces de las curvas calibradas de sensores; residuos e iteraciones |
| Trapecio compuesto, Simpson 1/3 compuesto, Romberg | Detención y viento; pruebas aisladas y cuadraturas de trayectorias numéricas RK por Hermite |
| RK2 de punto medio y RK4 clásico | Sistemas posición/velocidad, condiciones iniciales y pasos, tablas y comparación de estabilidad y orden |
| Teoría de errores transversal | Error absoluto, relativo y porcentual cuando se define, residuo, sensibilidad, condicionamiento y convergencia; magnitudes compatibles |
| Variables, unidades, procedencia de parámetros | Formularios documentados, modelos y escenarios sintéticos |
| Gráficos y procedimientos | Curvas numéricas, error por registro, gráficos específicos del método, selector de operación, etapas RK, sumas, pivotes LU, diferencias divididas y sistema del spline |
| Dos conclusiones por caso y conclusión integradora | Panel principal e informe académico |
| Persistencia relacional y DER | `der.png`, `schema.sql`, `schema_sqlite.sql`, `database.py`, `historial.js`; registros completos incluidos experimentos complementarios |
| Código, entradas, pruebas, instrucciones, README | Repositorio y archivos de validación |
| Informe, video de hasta 3 minutos y defensa | Entrega académica separada; video 166 s; defensa a cargo de los cuatro integrantes |

## Reproducción de pruebas

```sh
node test_motor_web.js
node test_semana2.js
node test_entradas.js
node test_final.js
node test_auditoria.js
node test_integracion_completa.js
python -m pip install -r requirements-auditoria.txt
python auditoria_independiente.py
python comprobar_vinculos.py
python -m unittest test_motor test_persistencia test_persistencia_integrada -v
```

- 60 pruebas JS previas (19 + 18 + 14 + 9), más verificación del motor lineal. 19 pruebas JS adicionales; 489 inspecciones de trazas (inicio, medio, final de métodos en los 12 escenarios). 16 pruebas Python totales, incluida la persistencia ampliada. No se afirma que todo algoritmo converja para cualquier entrada.
- 165 controles independientes previos y 222 nuevos aprobados. Los controles nuevos usan CubicHermiteSpline, trapecio y Simpson de SciPy, extrapolación de Romberg independiente, LAPACK, Brent, spline natural y polinomio de 70 dígitos. Límites explícitos en `contraste_integracion.json`.
- 12 escenarios base: 168 ejecuciones (72 originales + 96 complementarias). Con 2 experimentos personalizados: 14 experimentos, 207 ejecuciones, 9559 filas. Se conserva la falta de convergencia de Jacobi y Gauss-Seidel en matrices mal condicionadas dentro de 1000 pasos.
- SQLite: guardado, cierre, reapertura, recuperación, relanzamiento y comparación exacta de los 14 experimentos; integridad referencial verificada. La API local puede iniciar con `python app.py`.
- Chromium: recursos JS incorporados al documento por restricciones de navegación; 12 escenarios, 168 selecciones de métodos, último registro de cada método, ajuste del umbral, muestras propias y recálculo en memoria, cero errores JavaScript registrados. `test_ui_integrada.py` requiere Playwright y Chromium en Linux. No equivale a una prueba del origen público.

## Interpretación y límites

- La cuadratura aislada permite comprobar el integrador; la cuadratura sobre estados RK mide error combinado de EDO, reconstrucción e integración. El horizonte de referencia se conserva para comparar las familias.
- En deterioro se usa una escala sintética D0 nominal/u1*; el indicador calibrado es esa escala por la componente LU. Proyecciones de métodos sin criterio satisfecho no son verificadas.
- Sensores: corrección de sesgos sintéticos, no mediciones reales. El primer cruce ascendente detectado usa 1024 subdivisiones; no garantiza detectar cruces tangenciales o más estrechos. Se distingue error de raíz de error de reconstrucción.
- Los experimentos personalizados se guardan junto a su ejecución principal; no son un quinto módulo. IndexedDB se conserva por origen/perfil, no es una base compartida.
- GitHub Pages: comprobar después de publicar el acceso, las fotos externas y guardar → recargar → recuperar → relanzar. No se ha ensayado el origen público. Fotos documentales con créditos, no datos experimentales.
- El equipo debe confirmar sus menciones y aportes efectivos y realizar su defensa. El enlace real del repositorio y el de Pages se adjuntan a la entrega tras publicar.
