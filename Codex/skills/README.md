# Inventario de habilidades

## Habilidad del proyecto

| Nombre | Fuente única | Activación y resultado |
|---|---|---|
| `continuidad-redes` | [SKILL.md](../../.agents/skills/continuidad-redes/SKILL.md) | Recuperar, cerrar trabajo importante o migrar este proyecto; memoria actualizada, validación y punto de continuación |

No hay copia del SKILL.md en `Codex/skills/`; este índice enlaza a la ubicación
nativa `.agents/skills/`. El archivo tiene nombre/descripción YAML, entradas,
instrucciones, restricciones y salida esperada. No requiere metadata UI ni agentes.

No se hallaron skills propias previas. Se revisaron las habilidades de host
`openai-docs` y `skill-creator`; son recursos de la instalación, no se duplicaron.
No se crean skills de simulación, bibliografía o métricas todavía: no hay un
procedimiento experimental completo estable que empaquetar; las funciones
existentes ya están documentadas en el algoritmo.

En otra instancia se puede solicitar `$continuidad-redes` si aparece en el
selector o pedir lectura directa del archivo. Descubrimiento soportado por la
[guía oficial](https://learn.chatgpt.com/docs/build-skills), consultada el 2026-12-07;
la aparición automática en la instalación destino debe verificarse allí.
