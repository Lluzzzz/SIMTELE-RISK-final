# SIMTELE-RISK | Proyecto final

Universidad Mayor de San Andrés · Carrera de Informática · Métodos Numéricos · 2026.

Laboratorio educativo de modelación y simulación del transporte por cable inspirado en la movilidad metropolitana de La Paz y El Alto, Bolivia. El panel inicial incorpora la introducción territorial, pertinencia social, técnica y académica y fuentes institucionales. Cada módulo incluye una pregunta aplicada al transporte por cable y una interpretación vinculada a sus resultados. Los parámetros son sintéticos; no son mediciones ni instrucciones operativas de Mi Teleférico.

## Abrir y publicar

- GitHub Pages: subir el contenido de esta carpeta a la raíz del repositorio público independiente de la semana 3 (por ejemplo, `SIMTELE-RISK-Semana3`; conservar intactos los dos anteriores), rama `main`. En Settings → Pages, elegir Deploy from a branch, `main`, `/(root)`, Save. La página `index.html` usa recursos relativos y ejecuta el cálculo en JavaScript; no requiere servidor Python. El enlace aparece en Settings → Pages.
- Local: abrir terminal en la carpeta, ejecutar `py app.py` (Windows) o `python3 app.py` (Linux/macOS), y abrir http://127.0.0.1:8000. El servidor utiliza SQLite, incluido en Python. Los cálculos siguen ejecutándose en el navegador.

## Módulos y métodos

| Caso | Métodos |
|---|---|
| Detención | RK2 punto medio, RK4, trapecio compuesto, Simpson 1/3 compuesto, Romberg, bisección, Newton-Raphson, secante |
| Deterioro | Jacobi, Gauss-Seidel, LU con pivoteo, gradiente conjugado, Thomas de referencia, bisección, Newton-Raphson, secante |
| Oscilaciones | RK2, RK4, trapecio, Simpson, Romberg |
| Sensores | Lagrange, Newton por diferencias divididas, spline cúbico natural |

Los tres escenarios de cada caso son ejecutables. Seleccionar escenario, modificar parámetros, ejecutar y comparar. El criterio de parada de raíces combina residuo y cambio relativo (o cero exacto); el de lineales usa residuo relativo. Integración: cuatro refinamientos compuestos y siete niveles Romberg. EDO: horizonte fijo con paso T/n, error final y máximo. Interpolación: RMSE y error máximo sobre puntos excluidos. Las magnitudes de familias diferentes no se comparan directamente.

## Persistencia

En GitHub Pages, IndexedDB contiene seis almacenes y conserva los registros por origen y perfil del navegador. En el servidor local `app.py` se usa SQLite con seis tablas y claves foráneas. No hay sincronización entre usuarios ni entre los dos motores de almacenamiento. El historial se conserva al cerrar la pestaña y abrir el mismo origen/perfil, siempre que no se borren los datos del navegador. En local el archivo `simtele.sqlite3` permanece en disco.

1. Ejecutar un caso, pulsar Guardar experimento.
2. Recargar, abrir Historial, buscar el caso y seleccionar Abrir.
3. Verificar parámetros, tablas y gráficos; pulsar Relanzar para recalcular y comparar el resultado completo.
4. Exportar JSON para respaldo y portabilidad manual.

## Pruebas

`node test_semana2.js` (19 verificaciones nuevas); `node test_motor_web.js` (lineales); `py -m pip install -r requirements.txt` y `py -m unittest test_motor -v` (14 pruebas previas); `py -m unittest test_persistencia -v` (guardar, cerrar conexiones, recuperar y relanzar los doce casos con Node). El archivo `evidencia_persistencia.json` registra los conteos de la prueba. Los datos de referencia de todos los escenarios se encuentran en `experimentos_semana2.json` y en el Excel; `schema.sql` conserva el diseño PostgreSQL y `database.py` contiene las migraciones SQLite efectivamente utilizadas.

## Estructura

- `index.html`, `interfaz.js`: navegación, entradas, resultados y gráficos.
- `motor-web.js`: motor lineal de semana 1; `integracion.js`: métodos y modelos de semana 2.
- `historial.js`: IndexedDB / cliente de API; `app.py`, `database.py`: servicio y almacenamiento SQLite local.
- `motor.py`: referencia Python para sistemas lineales; pruebas y contraste previos.
- `der.png`, `schema.sql`: diseño de datos. Excel de las dos semanas y experimentos JSON.

## Límites

El modelo no está conectado a dispositivos físicos. Los valores de referencia de integración en viento se verifican con Simpson de 16384 y 32768 subintervalos sobre la respuesta analítica. La no convergencia de Jacobi/Gauss-Seidel bajo mal condicionamiento, la amplificación del ruido con nodos agrupados y la pérdida de precisión con paso grande son resultados del estudio, no fallos ocultados. La defensa presencial y la publicación efectiva corresponden al equipo.

## Desarrollo interactivo y entradas
Cada parámetro presenta símbolo, unidad, significado y dominio. Después de ejecutar, la sección Desarrollo del modelo sustituye los valores de la entrada vigente en las expresiones de referencia. El selector de algoritmo muestra recurrencia, primer paso o refinamiento, resultados, tablas completas e interpretación por método; las conclusiones comparan únicamente magnitudes de una misma familia. Los escenarios editados se identifican como configuraciones personalizadas. Al modificar una entrada se oculta el resultado anterior hasta ejecutar nuevamente. Los sensores se generan sintéticamente con n, amplitud de ruido y agrupamiento editables; la calibración lineal conserva un vector exacto fijo y genera b=Au* para verificar los algoritmos, y el deterioro temporal usa D0 independiente. `node test_entradas.js` reproduce 18 pruebas adicionales (9 configuraciones válidas, 8 rechazos y un control de tolerancia/límite). Se usa una expansión estable para kT pequeño en la referencia de frenado, evitando cancelación numérica cerca de k=0.

## Contexto territorial y fuentes

- [GAM La Paz: Diagnóstico PTDI](https://sitservicios.lapaz.bo/sit/ptdi/diagnostico.html).
- [Portal estatal: Mi Teleférico](https://www.gob.bo/entidades/empresa-estatal-de-transporte-por-cable-mi-teleferico).
- [Mi Teleférico: portal institucional](https://www.miteleferico.bo/).

Las fuentes respaldan únicamente el contexto urbano. El esquema del relieve es conceptual y las entradas de los modelos no son datos de operación reales.

## Laboratorio final

- Matriz integral de validación: 12 escenarios, 72 ejecuciones, 4621 registros.
- Detención: distancia disponible hipotética; representación de trayectoria y refinamiento.
- Deterioro: matriz SPD editable 4×4, vector independiente, perturbación configurable, referencia Cholesky y condición infinito.
- Oscilaciones: trayectoria conceptual y refinamiento n, 2n, 4n.
- Sensores: CSV t,y o entrada manual, 5–32 registros, índices interiores ocultos y mínimo 4 nodos de entrenamiento.
- Historial: búsqueda, filtro de fecha, comparación de dos registros del mismo caso, importación JSON con recálculo; exportación CSV/JSON e impresión. Los experimentos auxiliares de matrices y sensores se guardan junto con su ejecución principal y también se exportan en JSON y CSV.
- `SIMTELE_RISK_Calculos_Final.xlsx`: resumen de validación, refinamiento, sensibilidad y experimentos auxiliares; los libros de semanas 1 y 2 conservan las tablas históricas completas.
- `node test_final.js`: 14 pruebas de extensiones. Véase `VALIDACION_FINAL.md`.

## Fotografías

Las imágenes de Wikimedia Commons se cargan mediante enlaces externos, no se incluyen copias locales. La galería conserva atribución, fuente y licencia; si falla la carga puede abrirse el archivo original. Visualización con recorte CSS.

- [Línea Roja de Mi Teleférico en La Paz, Bolivia](https://commons.wikimedia.org/wiki/File:L%C3%ADnea_Roja_de_Mi_Telef%C3%A9rico_en_La_Paz,_Bolivia.jpg), EEJCC.
- [Teleférico La Paz - El Alto](https://commons.wikimedia.org/wiki/File:Telef%C3%A9rico_La_Paz_-_El_Alto.jpg), Hay Kranen.
- [Mi Teleférico, La Paz](https://commons.wikimedia.org/wiki/File:Mi_Telef%C3%A9rico,_La_Paz.jpg), Parallelepiped09.

Licencia de las tres: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Fotografías documentales; no implican respaldo institucional.

## Contraste independiente y estabilidad

El panel de validación incluye comparación con referencias, error relativo y estado del criterio; el estudio de refinamiento informa el orden observado y 5/7/9 niveles de Romberg. En EDO se calcula max |R(hλ)| para RK2/RK4. No se identifica estabilidad modal con precisión ni con seguridad real. El margen de detención se registra en el contexto del experimento principal.

Para repetir los controles independientes (opcional; no necesario para GitHub Pages):

```sh
python -m pip install -r requirements-auditoria.txt
python auditoria_independiente.py
node test_auditoria.js
```

Consultar `auditoria_independiente.json`, `auditoria_refinamiento.json`, `SIMTELE_RISK_Auditoria_Numerica.xlsx` y `VALIDACION_FINAL.md`.

## Integración final de familias y trazabilidad

- `vinculos.js`: cuadraturas sobre estados RK por Hermite; calibración del indicador temporal y de sensores; cruces de umbral; normalización de resultados auxiliares.
- `trazas.js` y `vinculos-ui.js`: selector de cualquier registro, operaciones sustituidas, curvas numéricas y gráficos por método; exportación y persistencia de resultados complementarios.
- `experimentos_integrados.json`: 14 experimentos reproducibles (12 escenarios y dos entradas personalizadas), 207 ejecuciones y 9559 registros.
- `SIMTELE_RISK_Integracion_Calculos.xlsx`: resumen de resultados, controles independientes, calibración y cruces. Los JSON conservan las tablas completas.
- `test_integracion_completa.js`, `comprobar_vinculos.py`, `test_persistencia_integrada.py`: pruebas complementarias.
- [Protocolo de integración](VALIDACION_INTEGRACION.md): correspondencia con la consigna, resultados y límites de verificación.
