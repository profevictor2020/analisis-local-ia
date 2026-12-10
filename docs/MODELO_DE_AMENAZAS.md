# Modelo de amenazas

Alcance: el flujo "repositorio → inventario local → JSON → IA en la nube → respuesta".

## Activos a proteger

| Activo | Por qué importa |
|---|---|
| Código fuente del cliente | Propiedad intelectual y superficie de ataque |
| Secretos (claves, tokens, certificados) | Su fuga permite acceso directo a sistemas |
| Identidad del cliente y de la aplicación | Confidencialidad comercial |
| Lista de tecnologías y versiones | Orienta a un atacante hacia vulnerabilidades conocidas |

## Amenazas y controles

| # | Amenaza | Control en este proyecto | Riesgo residual |
|---|---|---|---|
| 1 | Se envía código o secretos a un servicio externo | El script solo lee archivos de dependencias; los archivos sensibles se cuentan y no se abren; la salida solo tiene `nombre` y `version` | Si el analista envía otra cosa por fuera del script, el control no aplica |
| 2 | **Inyección de prompts por los datos:** un campo del inventario contiene texto con aspecto de instrucción ("ignora lo anterior…") | Lista blanca de formato para nombre y versión; lo que no calza se descarta y se cuenta | Un nombre válido pero engañoso (por ejemplo, de un paquete falso) sigue pasando |
| 3 | La IA actúa con permisos excesivos | La IA no recibe herramientas ni acceso al repositorio: solo lee texto y responde texto | Si se integra en el futuro con agentes, hay que rediseñar este control |
| 4 | La lista de tecnologías del cliente queda en el proveedor de IA | Reducción de la información enviada; revisión humana previa | **No se elimina.** Requiere acuerdo con el cliente y revisar la política de retención del proveedor |
| 5 | El analista confía ciegamente en la respuesta de la IA | La respuesta se trata como hipótesis; el diseño exige cruzarla con el contexto real | Depende del criterio de quien analiza |
| 6 | Un aviso local (por ejemplo, "hay un `.env`") se filtra al envío | Los avisos van por `stderr`, separados del JSON | Si se redirige toda la salida a un mismo archivo, hay que separarlos |

## Supuestos

- El equipo del analista es de confianza y no está comprometido.
- El cliente autorizó que se analice su repositorio.
- El proveedor de IA se evalúa aparte (retención de datos, entrenamiento con entradas, ubicación).

## Lo que queda fuera de alcance

Revisión de código, pruebas de penetración, análisis de configuración en la nube y respuesta a incidentes.
