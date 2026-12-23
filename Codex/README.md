# Memoria portable de ProyectosRedesInalambricas

Fecha de corte: **7 de diciembre de 2026**, zona `America/Guayaquil` (UTC−05).
Esta memoria conserva contexto y procedimientos dentro del proyecto. No depende
del historial de una cuenta. El respaldo de archivos se crea con el procedimiento
de [MIGRACION.md](MIGRACION.md); esta documentación por sí sola no contiene los datos ni pesos.

## Recuperar en una nueva sesión

1. Abrir la raíz del proyecto y leer [AGENTS.md](../AGENTS.md).
2. Leer [PROGRESO.md](PROGRESO.md) y [RESTRICCIONES.md](RESTRICCIONES.md).
3. Consultar [CONTEXTO.md](CONTEXTO.md) y [PENDIENTES.md](PENDIENTES.md).
4. Leer arquitectura, entorno y decisiones solo según la tarea. Contrastar con
   archivos y `git status`; la memoria refleja una fecha de corte.
5. Ejecutar la comprobación ligera descrita en [VALIDACION.md](VALIDACION.md).

## Índice y fuente canónica

| Documento o directorio | Finalidad |
|---|---|
| [CONTEXTO.md](CONTEXTO.md) | Investigación, metodología, preferencias y procedencia |
| [PROGRESO.md](PROGRESO.md) | Estado verificado y punto de continuación |
| [DECISIONES.md](DECISIONES.md) | Decisiones, alternativas y conflictos históricos |
| [ARQUITECTURA.md](ARQUITECTURA.md) | Componentes, contratos y flujo real |
| [ENTORNO.md](ENTORNO.md) | Dependencias y comandos relativos de reproducción |
| [RESTRICCIONES.md](RESTRICCIONES.md) | Conservación, límites y seguridad |
| [PENDIENTES.md](PENDIENTES.md) | Prioridades, dependencias y aceptación |
| [HISTORIAL.md](HISTORIAL.md) | Cronología trazable |
| [MIGRACION.md](MIGRACION.md) | Respaldo, traslado y recuperación por escenario |
| [INVENTARIO.md](INVENTARIO.md) | Mapa de recursos y estado Git |
| [VALIDACION.md](VALIDACION.md) | Comprobaciones, resultados y límites |
| [skills/README.md](skills/README.md) | Inventario de habilidades; sin duplicar SKILL.md |
| [agents/README.md](agents/README.md) | Roles opcionales documentados, no agentes instalados |
| [prompts/RECUPERAR.md](prompts/RECUPERAR.md) | Mensaje exacto para iniciar otra instancia |
| [config/PORTABILIDAD.md](config/PORTABILIDAD.md) | Proyecto frente a cuenta/equipo y permisos |
| [config/inventario_base.json](config/inventario_base.json) | Rutas, tamaños y SHA-256 de los 689 archivos originales inventariados |
| [references/FUENTES.md](references/FUENTES.md) | Evidencias, bibliografía y adjuntos originales |
| [sessions/README.md](sessions/README.md) | Cobertura de chats revisados y registros de sesiones |
| [scripts/verificar_memoria.py](scripts/verificar_memoria.py) | Comprobación local de memoria, recursos y hashes |
| [scripts/respaldar_proyecto.py](scripts/respaldar_proyecto.py) | ZIP verificado con datos e historial Git portable |

## Grados de certeza

- **Confirmado:** observado en archivos, código, herramientas o solicitud actual.
- **Histórico:** consta en chat o evidencia guardada; no equivale a repetir la prueba hoy.
- **Inferido:** interpretación indicada expresamente, no requisito aprobado.
- **Estimado:** cálculo o aproximación con base declarada; no medición nueva.
- **Pendiente de verificar:** hay una propuesta o evidencia insuficiente.
- **No disponible:** no accesible o no recuperado. No completar por suposición.

La actualización es una regla de trabajo de `AGENTS.md` y de la habilidad local;
no es una automatización de fondo. Antes de tareas importantes recuperar contexto;
al terminar actualizar progreso, pendientes, decisiones, historial, validación y
resumen de sesión. Conservar instrucciones textuales históricas como referencia,
sin convertir pedidos antiguos en tareas nuevas.
