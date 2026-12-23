# Configuración de proyecto, instalación y cuenta

## Separación práctica

| Capa | Qué se conserva aquí | Qué configurar de nuevo |
|---|---|---|
| Proyecto | Código, parámetros, requirements, pesos, datos del ZIP, memoria, instrucciones y habilidad | Abrir raíz correcta; comprobar permisos |
| Entorno científico | Versiones y comandos en `ENTORNO.md` | Python/venv, wheels compatibles, Qt y opcionalmente LaTeX |
| Codex | `AGENTS.md`, `.agents/skills/continuidad-redes/SKILL.md` y prompt de recuperación | Instalar aplicación/CLI, autenticar y verificar descubrimiento de instrucciones/skill |
| Cuenta/espacio | Solo descripción de capacidades utilizadas | Suscripción/acceso, modelos disponibles, límites, políticas administrativas y conectores |
| Integraciones | Nombres y necesidad, sin tokens | Autorización GitHub/Overleaf si se solicitan; no necesarias para inferencia local |

No se crearon `.codex/config.toml`, servidores MCP ni configuración global. Los
scripts nuevos utilizan Python estándar y Git local opcional; no necesitan un
servidor MCP. No se copió `auth.json`, cookies, claves o una carpeta global de Codex.

## Capacidades observadas durante la preparación

- Herramientas locales de lectura/escritura y PowerShell.
- Herramientas de Codex desktop para listar y leer chats; utilizadas solo para
  recuperar cinco chats ligados a este proyecto, no para escribir a terceros.
- Navegación a documentación oficial para verificar instrucciones/skills y los
  límites de migración de cuenta. Fuentes públicas en `references/FUENTES.md`.
- Habilidades de host `openai-docs` y `skill-creator` aplicadas en esta sesión.
  Otras habilidades documentales del host están disponibles hoy, pero no se
  copian ni son dependencias de la aplicación Python.
- Interfaces de subagentes disponibles en la sesión; no se instanciaron ni se
  configuraron nuevos agentes personalizados. Perfiles opcionales en `agents/`.

Los chats inspeccionados reportaron `gpt-6.1-sol`, con esfuerzos distintos según
el chat; son metadatos históricos, no un requisito del proyecto. No se fija un
modelo para la recuperación y no se promete su disponibilidad en otra cuenta.
No se inspeccionaron configuraciones globales con posibles secretos para copiar
MCP/plugins. Las herramientas expuestas por el host no prueban que exista una
configuración exportable dentro del proyecto.

## Permisos y variables

Lectura del árbol y escritura local para nuevas tareas; lectura de `.git` para
el bundle. No hacen falta permisos de red para verificar hashes o abrir pesos
ya presentes. Instalar dependencias o descargar datos faltantes sí requiere red.
La política de ejecución de PowerShell puede bloquear `.ps1`; usar Python directo.
Escritura en `.agents/` puede tener controles especiales en otras instalaciones.

No hay variables secretas requeridas observadas. Variables técnicas opcionales
en `ENTORNO.md`. No trasladar excepciones de sandbox, perfiles de permisos ni
credenciales del equipo como si fueran parte del experimento.

La regla de actualizar la memoria vive en los archivos: no hay tarea programada,
hook o servicio que capture automáticamente sesiones futuras. Si Codex no descubre
la habilidad, leer el `SKILL.md` directamente y reiniciar una sesión cuando proceda.
