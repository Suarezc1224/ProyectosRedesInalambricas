# 23 de diciembre de 2026 · Pérdidas por región

**Solicitud.** Explicar la aleatoriedad de los borrados, seleccionar objeto o fondo a partir de las etiquetas y usar una foto de COCO como referencia.

**Trabajo realizado.** Se recuperaron las 64 máscaras de la validación del piloto. Se añadió el selector COCO, una máscara binaria para fotos propias y las pestañas Regiones y Comparar. La [guía técnica](../../Algoritmo/ESCENARIOS_COCO.md) documenta criterios, fuentes, controles, ejemplo reproducible y archivos generados. La consola protege las carpetas con evidencias y crea un destino fechado por defecto.

**Verificación.** Pasaron las [45 pruebas](../../Algoritmo/resultados/escenarios_coco/pruebas/pruebas.json) y el arranque con `abrir_interfaz.cmd --comprobar`. Se contrastaron manualmente la superposición en la foto de la jirafa y las vistas de la aplicación fuera de pantalla. El [control entre ejecuciones](../../Algoritmo/resultados/escenarios_coco/control.json) verificó las tres selecciones principales al 25 %, el 0 %, el 100 % general y el rechazo de una comparación al 40 %. Las figuras de consola e interfaz coincidieron en SHA-256.

**Continuación.** Integrar cajas de detección de los mismos IDs, revisar alineación y sensibilidad a los umbrales con validación y definir las tasas y repeticiones del estudio. Se mantuvieron intactos los pesos del proyecto, las evidencias previas y la partición reservada para test. La ampliación constituye un piloto de la fase 2.
