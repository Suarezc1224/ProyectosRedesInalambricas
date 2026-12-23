# Implementación 1.1 y piloto 1.2 — 2 y 7 de diciembre de 2026

Fuente: chat «Identifica proyectos y entregables», informes y registros locales.
Objetivo: identificar entregables y materializar prototipo, GUI y entrenamiento.

Solicitudes: implementar primer entregable en `Algoritmo`, resolver ejecución
bloqueada de `.ps1`, disponer de interfaz y completar 1.2.

Decisiones/procedimientos: módulos Python/PyTorch por parches, PEC exacto y
decoder con máscara; lanzador CMD; GUI que invoca CLI en proceso separado.
Entrenamiento COCO piloto en dos etapas y validación separada; no usar test.

Archivos: `Algoritmo/` (código, requirements, GUI, tests, informes, pesos y
resultados); mapa preciso en `Codex/INVENTARIO.md` y manifiesto base.

Resultados históricos: prototipo con 17 pruebas, ampliación GUI a 23; después
piloto 256/64/32, 30 épocas, mejor 29, promedio MSE 0,0123341 y 32 pruebas
correctas. Las cifras completas están en `PROGRESO.md` y registros originales.

Error y solución: política PowerShell impidió ejecutar `.ps1`; se ofreció Python
directo y `abrir_interfaz.cmd`, sin cambio global de política. Reconstrucciones
iniciales uniformes se identificaron como pesos sin entrenar, no desempeño del estudio.

Pendiente: reporte 1.3 y actividades 2–4. Continuación: usar el modelo entrenado
existente, conservar inicial/intermedios, no repetir piloto para recuperar contexto.
