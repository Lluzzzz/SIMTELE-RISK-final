# Registro histórico de validación de escenarios base

La extensión final y los controles complementarios se describen en [VALIDACION_INTEGRACION.md](VALIDACION_INTEGRACION.md).

# Validación final del laboratorio

## Ejecuciones reproducidas

- `node test_semana2.js`: 19 pruebas aprobadas.
- `node test_entradas.js`: 18 pruebas aprobadas.
- `node test_final.js`: 14 pruebas aprobadas (matriz SPD editable, vector nulo, matrices singulares/no SPD, puntos ocultos, nodos duplicados, refinamiento de seis escenarios).
- `node test_motor_web.js`: tres escenarios y validación de entradas, aprobados.
- `python -m unittest -v test_motor test_persistencia`: 15 pruebas aprobadas. La prueba de persistencia recupera y relanza los 12 experimentos con igualdad exacta y verifica integridad referencial.
- Chromium, recursos incorporados en el documento: 12 escenarios, 72 procedimientos, panel de comparación de 72 filas, refinamiento, matriz y sensores personalizados, exportación CSV. No se observaron errores JavaScript en el recorrido ejecutado. La navegación HTTP/HTTPS de ensayo fue bloqueada por el entorno, por lo que no se pudo comprobar IndexedDB en el origen publicado.

## Resultados

12 escenarios, 72 ejecuciones (incluye referencias), 4621 registros. Los resultados base son reproducibles; `validacion_final.json` incorpora 90 filas de refinamiento y los casos auxiliares. Los libros anteriores contienen el detalle completo. Las no convergencias y los errores grandes no se ocultan: Jacobi y Gauss-Seidel, caso mal condicionado, alcanzan el máximo de iteraciones; los polinomios amplifican el ruido con nodos agrupados. Se distinguen residuo, error, sensibilidad y riesgo físico hipotético.

## Protocolo de comprobación del despliegue

1. Abrir el sitio publicado en el navegador, entrar en cuatro casos y ejecutar sus tres escenarios.
2. Cambiar un parámetro, recalcular y revisar explicación, tabla y gráfica.
3. Guardar una simulación, cerrar la pestaña, volver a abrir el mismo origen/perfil y recuperar el registro desde Historial.
4. Relanzar y comprobar coincidencia, comparar dos registros del mismo caso y exportar CSV/JSON. Importar el JSON principal para recalcular desde sus entradas.
5. Confirmar que las tres imágenes documentales se cargan o que se puede acceder a sus fuentes; dependen de conectividad externa.
6. Conservar enlaces de repositorio y aplicación. Para demostrar base relacional local ejecutar `python app.py` y repetir la recuperación SQLite.

Los experimentos auxiliares de matriz y registros propios se exportan como JSON separado; no se guardan en el historial principal. No se documentan aportes individuales ni menciones específicas sin confirmación del equipo.

## Contraste independiente, estabilidad y refinamiento

- `python auditoria_independiente.py`: 165/165 controles de referencia y error sobre 12 escenarios, 72 ejecuciones y 4621 registros. Referencias externas al motor: DOP853 con evento de detención, DOP853 con integral aumentada, LAPACK, Brent, autovalores y valores singulares, interpolación con mpmath (70 dígitos) y CubicSpline de SciPy. Cada control tiene un límite absoluto + relativo, según la magnitud; los resultados completos se registran en `auditoria_independiente.json`.
- `node test_auditoria.js`: 9 pruebas adicionales. El archivo `auditoria_refinamiento.json` contiene 90 resultados de refinamiento y 12 diagnósticos modales. Se distingue el error máximo en posición del error absoluto de cuadratura. Se calcula el orden observado cuando procede y se amplía Romberg a 5, 7 y 9 niveles en el estudio complementario. Los 90 resultados del refinamiento anterior se conservan como evidencia histórica con Romberg fijo.
- En viento mal condicionado, con la malla base, máx. |R2| = 1.0000591043 y máx. |R4| = 0.9999059587. Se advierte amplificación modal numérica sin equipararla a riesgo físico.
- Chromium con recursos incorporados: se repitió navegación de 12 escenarios y 72 procedimientos, comparación, validación de estabilidad, refinamiento, matrices y sensores auxiliares, CSV y actualización del margen. Sin errores JS en ese recorrido. El margen se añade al contexto de ejecución persistible, sin modificar las ecuaciones.
- El libro `SIMTELE_RISK_Auditoria_Numerica.xlsx` reúne los controles, refinamientos y estabilidad, con fórmulas de verificación.
- La prueba pública de IndexedDB, disponibilidad de fotos y enlace real sigue pendiente; los aportes/menciones deben confirmarse por el equipo. Los auxiliares se exportan por separado.
