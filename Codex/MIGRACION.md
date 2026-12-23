# Respaldo y recuperación entre sesiones, cuentas y equipos

## Qué viaja y qué no

El proyecto y su memoria son archivos locales. Se conservan código, documentos,
pesos, datos ignorados y cambios sin commit. No se garantiza migración de chats,
memoria de ChatGPT, suscripciones, permisos, conectores, modelos o herramientas.
No se modificó ninguna cuenta ni se inició una fusión de espacios.

En las guías oficiales consultadas el 2026-12-07, cargar conversaciones exportadas
en otra cuenta personal aporta referencia en un chat, sin restaurar historial,
memorias o ajustes. Business/Enterprise no ofrecen exportación de datos desde
los ajustes de ChatGPT. Consultar la
[guía de transferencia](https://help.openai.com/en/articles/9106926-transfer-exported-conversations-between-chatgpt-accounts).

La fusión con un espacio organizacional cambia el control de acceso y no ofrece
un deshacer para devolver el contenido al personal; la disponibilidad posterior
depende de las políticas del espacio. Guardar los archivos autorizados antes
de perder acceso. Ver [guía de migración de espacios](https://help.openai.com/en/articles/8801890-migrating-your-personal-workspace-to-chatgpt-business-or-enterprise).
Revisar esas políticas de nuevo cuando se migre; no se asumió un viaje automático Plus→Business→Plus.

## Crear un respaldo local nuevo

Detener ediciones concurrentes al tomar una instantánea coherente. Desde la raíz:

```powershell
& .\Algoritmo\.venv\Scripts\python.exe -B .\Codex\scripts\verificar_memoria.py --datos
& .\Algoritmo\.venv\Scripts\python.exe -B .\Codex\scripts\respaldar_proyecto.py
```

Si no existe venv, estos scripts usan Python estándar 3.12, sin paquetes externos:
`python -B Codex/scripts/verificar_memoria.py --datos` y
`python -B Codex/scripts/respaldar_proyecto.py`.

El segundo comando crea en `Codex/backups/` un ZIP de nombre único UTC y su
`.zip.sha256`. Verifica todos los bytes mediante SHA-256, y contiene:

- Árbol de trabajo, incluida la memoria y `.agents/`, datos COCO locales,
  pesos, resultados, fuentes, temporales documentales y archivos sin seguimiento.
- `_RESPALDO_MANIFIESTO.json`: hashes y tamaños de cada entrada, exclusiones y HEAD.
- `historial.git.bundle` si existe `.git`: objetos y referencias de Git,
  verificados con `git bundle verify`; no necesita commit ni push nuevos.

Excluye `.git/`, venvs, cachés Python/Node, otros respaldos, enlaces/junctions,
directorios de claves y nombres comunes de credenciales, `.env` excepto
`.env.example`, claves PEM/KEY/P12/PFX. La lista exacta aparece en la salida y
manifiesto. Los filtros no son un auditor de secretos universal: antes de agregar
configuraciones privadas nuevas, revisar que no contengan valores sensibles.
El historial Git también puede contener material antiguo; no publicar el bundle.

El ZIP no contiene una instalación funcional de Codex, Python o LaTeX. El bundle
no conserva el índice/staging, reflogs, hooks, configuración de remotos ni estado
de autenticación; conserva commits/referencias. Cambios sin commit sobreviven
en el árbol del ZIP. Copiar solo un clone o el bundle perdería los datos ignorados
y cambios no confirmados.

Verificación independiente (usar el nombre real impreso por el script):

```powershell
python -B .\Codex\scripts\respaldar_proyecto.py --verificar .\Codex\backups\NOMBRE_REAL.zip
Get-FileHash -Algorithm SHA256 -LiteralPath .\Codex\backups\NOMBRE_REAL.zip
```

Comparar con el `.sha256`. Copiar ZIP y hash a un medio independiente autorizado.
Esta sesión crea respaldo local; no hace esa segunda copia. OneDrive de la misma
cuenta y disco no constituye por sí solo una copia independiente verificada.

## Misma máquina, otra sesión, modelo o cuenta

1. Conservar la carpeta local y su respaldo antes de cambiar acceso.
2. Autenticar Codex en la cuenta/espacio elegido con permisos sobre esa carpeta.
3. Abrir la raíz del proyecto. Iniciar un chat nuevo y pegar
   [prompts/RECUPERAR.md](prompts/RECUPERAR.md).
4. Comprobar lectura de `AGENTS.md` y habilidad local; si no aparece la habilidad,
   solicitar lectura directa. La [guía de instrucciones](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
   y la [guía de skills](https://learn.chatgpt.com/docs/build-skills) documentan esos mecanismos.
5. Verificar archivos y entorno antes de continuar desde `PROGRESO.md`.

## Otro equipo o instalación limpia

1. Transferir el ZIP y hash por un medio autorizado. Verificar SHA-256 antes de
   extraer. Elegir una carpeta **nueva y vacía**, no sobrescribir otro proyecto.
2. Extraer con el gestor de ZIP local. Comprobar que la raíz resultante contiene
   `AGENTS.md`, `Algoritmo/`, `Presentaciones/`, `Codex/` y `.agents/`.
3. Con Python estándar ejecutar `python -B Codex/scripts/verificar_memoria.py --datos`.
   Si falta Python, leer primero la documentación y prepararlo según `ENTORNO.md`.
4. Opcional, recuperar historial sin red ni commit. En la raíz extraída, solo
   si **no existe `.git`**, ejecutar:

```powershell
git init
git fetch .\historial.git.bundle 'refs/heads/main:refs/remotes/respaldo/main'
git symbolic-ref HEAD refs/heads/main
git update-ref refs/heads/main refs/remotes/respaldo/main
git reset --mixed HEAD
git status --short --branch
```

Estos comandos son para el destino nuevo. `reset --mixed` reconstruye el índice
contra el commit sin sobrescribir el árbol extraído; así se reconocen los cambios
sin commit. **No usar `reset --hard`, `clean` ni `checkout -f`.** El bundle puede
contener otras referencias: consultar `git bundle list-heads historial.git.bundle`
y recuperarlas si se necesitan. No se conecta `origin` ni se publica nada.
Este procedimiento de reconstrucción Git se validó en una carpeta aislada de
recuperación según `VALIDACION.md`; otro SO/equipo permanece sin verificar.

5. Crear venv nuevo e instalar solo si hace falta según [ENTORNO.md](ENTORNO.md).
   Revisar wheels CPU/Qt y datos; no editar rutas históricas en evidencias originales.
6. Instalar/autenticar Codex, conceder acceso local y reconectar GitHub/Overleaf
   solo si la siguiente tarea lo requiere. Plugins/MCP de la cuenta no viajan en el ZIP.
7. Abrir la raíz y pegar el prompt de recuperación. Registrar la sesión nueva,
   pruebas realizadas y diferencias del destino.

## Recuperación de datos faltantes y riesgos pendientes

Las 352 imágenes están verificadas en el equipo origen y en el respaldo. Si
solo se usa Git, faltarán. Recuperarlas preferentemente del ZIP; no seleccionar
otra muestra silenciosamente. `preparar_coco.py` permite crear una muestra en
otro destino, pero no ofrece restauración exacta de un manifiesto existente:
la integridad se comprueba contra los hashes originales. No volver a descargar
por rutina ni asumir disponibilidad eterna de URL/licencias de COCO.

No se han validado migración de cuenta real, acceso Business, políticas de la
organización, otro equipo/SO, instalación desde cero o regeneración documental.
La memoria permite continuar y detectar esas carencias; no es prueba de
reproducibilidad total ni copia de todas las conversaciones de la cuenta.
