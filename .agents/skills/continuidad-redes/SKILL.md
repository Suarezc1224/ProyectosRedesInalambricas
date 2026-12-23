---
name: continuidad-redes
description: Recuperar, actualizar o migrar la memoria local de ProyectosRedesInalambricas al iniciar o cerrar trabajo importante sobre este proyecto.
---

# Continuidad de la investigación CNN-JSCC

## Entradas y activación

Aplicar al retomar este proyecto sin historial, cerrar una tarea importante o
preparar su migración. Entradas: solicitud actual, raíz del proyecto, estado Git,
`AGENTS.md` y memoria en `Codex/`. No usar como permiso para ejecutar experimentos.

## Recuperar

- Localizar la raíz por `AGENTS.md` y `Algoritmo/`; no depender de la ruta del equipo.
- Leer `AGENTS.md`, `Codex/README.md`, `Codex/PROGRESO.md` y
  `Codex/RESTRICCIONES.md`. Leer después solo los documentos y fuentes relevantes.
- Contrastar la tarea y los pendientes con el código, manifiestos y Git actuales.
  Los adjuntos de `Codex/references/` son históricos y pueden estar superados;
  las discrepancias conocidas están en `Codex/DECISIONES.md`.
- Para una comprobación local sin inferencia ni entrenamiento, ejecutar desde
  la raíz `python -B Codex/scripts/verificar_memoria.py`. Si hay fallos,
  conservar evidencias y distinguir un entorno incompleto de un error del código.

## Actualizar y entregar

- Modificar `PROGRESO.md` y `PENDIENTES.md` según resultados reales. Registrar
  decisiones nuevas en `DECISIONES.md`, hechos en `HISTORIAL.md`, controles en
  `VALIDACION.md` y una sesión fechada en `sessions/` con punto de continuación.
- Mantener la explicación técnica en su documento canónico; usar enlaces en
  otros documentos. Inventariar recursos nuevos sin copiar configuraciones globales.
- Si se solicita respaldo, usar `Codex/scripts/respaldar_proyecto.py` y consultar
  `Codex/MIGRACION.md`. Verificar el ZIP antes de declararlo utilizable.
- Entregar archivos cambiados, resultados, límites y siguiente paso. No declarar
  una migración totalmente reproducible sin probar el destino.

## Restricciones y salida esperada

No tocar evidencias originales, usar datos de prueba para ajustar el modelo,
reentrenar por rutina, cambiar configuraciones globales, publicar, hacer commits
o copiar credenciales. No afirmar que chats o herramientas de la cuenta viajan
con el proyecto. No generar agentes nativos sin necesidad confirmada.

Salida: memoria coherente y con fuentes, validación registrada y un punto de
continuación concreto. Los criterios completos están en `Codex/VALIDACION.md`.
