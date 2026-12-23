# Continuidad de ProyectosRedesInalambricas

Investigación sobre el efecto de pérdidas espaciales de paquetes en reconstrucción
CNN-JSCC y detección de objetos. Implementación en `Algoritmo/`; informes y
presentaciones en `Presentaciones/`. El entregable 1.2 es un piloto, no la
evaluación experimental final.

## Recuperación y mantenimiento

1. Leer `Codex/README.md`, `Codex/PROGRESO.md` y `Codex/RESTRICCIONES.md`.
2. Consultar `Codex/CONTEXTO.md` y los documentos pertinentes a la tarea;
   contrastar siempre con archivos y estado Git actuales. Respetar instrucciones
   adicionales en subdirectorios y posibles `AGENTS.override.md`.
3. Para recuperar o cerrar una sesión, usar la habilidad local
   `.agents/skills/continuidad-redes/SKILL.md`; si no se descubre, leerla directamente.
4. Tras trabajo importante, actualizar progreso, pendientes, decisiones nuevas,
   historial y validación, y guardar un resumen en `Codex/sessions/`. No duplicar
   explicaciones: enlazar la fuente canónica. La memoria requiere esta actualización;
   no hay sincronización automática con chats ni con la memoria de una cuenta.

## Reglas del proyecto

- Trabajar en español, distinguir hechos comprobados, registros históricos,
  inferencias y datos pendientes. No inventar conversaciones ni resultados.
- Conservar originales, pesos, datos y evidencias. No sobrescribir salidas de
  demostraciones o pruebas; usar destinos nuevos cuando proceda. No ejecutar
  entrenamientos o experimentos costosos solo para recuperar contexto.
- No eliminar entornos, reinstalar dependencias innecesariamente, modificar
  otros proyectos, repositorios externos o configuración global. No hacer
  commits, pushes ni publicaciones automáticamente. No copiar secretos.
- Mantener la correspondencia parche-paquete, paquetes de igual tamaño y K
  exacto por comparación. Separar train/val/test; test no participa en ajuste.
- El alcance es simulación PEC: sin enlace físico, hardware, AWGN/Rayleigh o
  comparación experimental CNN/Transformers. mAP es métrica de conjunto;
  MSE de entrenamiento no demuestra conservación semántica.
- Antes de editar LaTeX, consultar las preferencias por documento en
  `Codex/CONTEXTO.md`. No trasladar instrucciones antiguas de una presentación
  a todas las demás. No compilar el informe Elsevier por defecto.
- No asumir que un agente o una integración está configurado por existir una
  descripción. `Codex/agents/README.md` contiene roles reutilizables, no agentes activos.

Para migrar: `Codex/MIGRACION.md`. Para comprobar sin entrenar:
`python -B Codex/scripts/verificar_memoria.py` desde la raíz.
