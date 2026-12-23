# Fuentes y procedencia

## Evidencia local prioritaria

1. `Algoritmo/README.md`, `INFORME_ENTREGABLE_1_1.md` y `INFORME_ENTREGABLE_1_2.md`:
   flujo real, entregables y limitaciones. Contrastar sus cifras con JSON/código.
2. `Algoritmo/modelos/entregable_1_2/resumen_entrenamiento.json`, historial,
   configuración, particiones, `codigo/hashes_fuentes.json` y pesos: trazabilidad
   primaria de 1.2. Hash y datos comprobados durante esta sesión; no reentrenados.
3. `Algoritmo/resultados/verificacion/pruebas.json` y
   `resultados/entregable_1_2/verificacion_modelo.json`: resultados históricos.
4. `Presentaciones/Suarez-Chunchi-Actividades/bare_jrnl.tex`: metodología,
   objetivos, actividades y riesgos; `Cronograma_OpenProject.pdf` es el calendario
   visual de referencia. Su PDF compilado puede ser anterior a cambios de fuente.
5. Informe `elsarticle-template-num.tex` en `Presentaciones/PRI_Chunchi_Suarez_…/`:
   estructura editorial para Overleaf y evidencia de entregables.
6. Chats revisados: [cobertura y registros](../sessions/README.md). Son fuentes
   de preferencias/decisiones, no prueba independiente de resultados científicos.

## Solicitud y contextos recuperados textualmente

| Copia local | Procedencia y uso |
|---|---|
| [solicitud_memoria_2026-12-07.txt](solicitud_memoria_2026-12-07.txt) | Adjunto actual del usuario; encargo de continuidad completo |
| [contexto_general_historico.txt](contexto_general_historico.txt) | Adjunto `307a4d5c-5457-4e0e-b641-c6adaa2df23d`, citado en chat de investigación; propuesta inicial |
| [contexto_completo_historico.txt](contexto_completo_historico.txt) | Adjunto `2173165b-4c9b-41ad-ad54-c4ef5a5030e3`, citado en «Informe»; contexto detallado |

Las copias conservan la redacción original; las dos históricas contienen tareas
y estados superados. No ejecutarlas como solicitudes nuevas. Precedencia y
discrepancias en [DECISIONES.md](../DECISIONES.md). No se copiaron adjuntos gráficos
temporales ni otros proyectos del usuario.

## Bibliografía de investigación ya utilizada

Se inventarían las entradas tal como están en el LaTeX; **no se revisaron los
artículos completos ni se certifica su exactitud bibliográfica en esta sesión**.
Antes de una nueva cita formal verificar autores, versión, año y alcance en la
fuente original. No atribuir resultados ajenos al prototipo.

| Clave en `.tex` | Referencia registrada |
|---|---|
| `deepjscc` | Bourtsoulatze, Kurka y Gündüz, Deep Joint Source-Channel Coding for Wireless Image Transmission; DOI `10.1109/TCCN.2019.2919300` |
| `liu_tosc` | Task-Oriented Image Semantic Communication Based on Rate-Distortion Theory; arXiv `2201.10929` |
| `lokumarambage_semantic` | Wireless End-to-End Image Transmission System Using Semantic Communications; DOI `10.1109/ACCESS.2023.3266656` |
| `kang_task` | Task-Oriented Image Transmission for Scene Classification in Unmanned Aerial Systems; arXiv `2112.10948` |
| `xiao_background` | Noise or Signal: The Role of Image Backgrounds in Object Recognition; OpenReview `gl3D-xY7wLq` |
| `naseer_vit` | Intriguing Properties of Vision Transformers; arXiv `2105.10497`; antecedente, no experimento CNN/Transformer del proyecto |
| `choi_roi` | Region-of-Interest-Guided Deep Joint Source-Channel Coding for Image Transmission; arXiv `2506.01269` |
| `esfahanizadeh_erasure` | Block Erasure-Aware Semantic Multimedia Compression via JSCC Autoencoder; arXiv `2601.20707` |
| `hse_riesgos` | HSE, Risk assessment: Steps needed to manage risk; consulta histórica 16 nov. 2026 en el `.tex` |
| `nist_riesgos` | NIST AI RMF 1.0; DOI `10.6028/NIST.AI.100-1` |

Datos: manifiesto COCO registra URL original, licencia y hash por imagen;
documentación de COCO/COCO-Stuff enlazada en README del algoritmo. No redistribuir
datos sin revisar sus licencias. El `.bib` de plantilla no sustituye estas entradas.

## Documentación oficial consultada para esta implementación

Consulta: 2026-12-07. Se usó navegación solo para documentación pública, sin enviar
archivos privados. Los enlaces originalmente `developers.openai.com/codex/…`
redirigieron a ChatGPT Learn en esta consulta.

- [Instrucciones con AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md):
  ubicación raíz, instrucciones por directorio y recuperación en nueva sesión.
- [Skills](https://learn.chatgpt.com/docs/build-skills): formato SKILL.md y
  descubrimiento de `.agents/skills/` de repositorio.
- [Transferencia de conversaciones entre cuentas](https://help.openai.com/en/articles/9106926-transfer-exported-conversations-between-chatgpt-accounts):
  diferencia entre referencia exportada y migración de cuenta.
- [Migración personal a Business/Enterprise](https://help.openai.com/en/articles/8801890-migrating-your-personal-workspace-to-chatgpt-business-or-enterprise):
  acceso organizacional y límites de retorno/exportación.

Las guías pueden cambiar; reconsultarlas cuando una migración real lo requiera.
No se copiaron manuales completos, paquetes de skills del host ni credenciales.
