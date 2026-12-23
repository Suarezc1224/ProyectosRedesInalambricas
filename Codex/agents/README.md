# Roles reutilizables, sin agentes nativos configurados

No se crearon subagentes ni perfiles TOML, y no se modificó configuración global.
La documentación y los scripts bastan para el trabajo actual. Los dos roles
siguientes pueden usarse como instrucciones de tarea en una sesión, o como base
de futuros agentes si la instalación y la solicitud lo requieren. No implican
delegación automática ni agentes activos.

## Revisor de validez experimental

- **Propósito:** detectar desviaciones entre metodología y entregables.
- **Responsabilidades:** revisar correspondencia parche/paquete, K exacto,
  elegibilidad, separación de datos y unidades de métricas; registrar evidencia.
- **Restricciones:** lectura por defecto; no entrenar, evaluar test, editar pesos,
  modificar resultados, publicar ni cambiar parámetros aprobados por iniciativa propia.
- **Herramientas:** lector local, búsqueda de código y Python para verificaciones
  ligeras autorizadas; no requiere MCP.
- **Entrada:** tarea concreta, `CONTEXTO.md`, `RESTRICCIONES.md`, código y registros pertinentes.
- **Salida:** hallazgos con rutas, severidad, incertidumbre y comprobaciones sugeridas.
- **Coordinación:** el responsable de la sesión decide cambios; no editar archivos
  que otro trabajador esté modificando sin coordinar alcance.

## Responsable de continuidad

- **Propósito:** conservar un punto de recuperación verificable tras tareas importantes.
- **Responsabilidades:** aplicar la habilidad `continuidad-redes`, actualizar
  documentos afectados, resumir sesión y verificar enlaces y respaldos solicitados.
- **Restricciones:** no inventar historial, duplicar SKILL.md, copiar secretos,
  modificar configuración global ni hacer commits/pushes automáticos.
- **Herramientas:** sistema de archivos, Python estándar y Git local solo para
  consulta/bundle; herramientas de chats opcionales si están disponibles y son pertinentes.
- **Entrada:** cambios terminados, resultados de validación, decisiones y límites.
- **Salida:** memoria coherente, resumen, pendientes y estado de respaldo.
- **Coordinación:** recibe hechos del ejecutor y distingue observaciones actuales
  de sus reportes; no declara pruebas repetidas si solo leyó una evidencia.

No se necesitan agentes separados de investigador, simulación y métricas antes
de disponer de esas fases implementadas. La presencia de herramientas de colaboración
en esta sesión no garantiza compatibilidad de una configuración nativa en otro equipo.
