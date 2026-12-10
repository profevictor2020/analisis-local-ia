# Análisis local, IA solo con inventario

**Cómo usar un modelo de lenguaje en el análisis de seguridad de una aplicación sin entregarle el código, los secretos ni el nombre del cliente.**

Este repositorio es una implementación mínima y probada de un patrón de diseño: *todo lo que toca el repositorio ocurre en local; a la IA en la nube solo llega un inventario depurado de tecnologías*. Incluye el script, sus pruebas automáticas, un modelo de amenazas y un ejemplo de cómo hacerle la pregunta a la IA.

> Autor: **Víctor Marín** · Ingeniero en Informática, Magíster en Seguridad de la Información y Ciberseguridad, estudiante del Doctorado en Inteligencia Artificial.

---

## Por qué importa

Usar IA para revisar la seguridad de una aplicación es tentador: el modelo conecta tecnologías con riesgos conocidos mucho más rápido que una persona. Pero el repositorio de un cliente contiene código propio, configuración y, muchas veces, credenciales. Subirlo entero a un servicio externo es una decisión de riesgo que casi ningún cliente debería aceptar sin entender.

La pregunta de diseño es entonces: **¿cuál es la mínima información que la IA necesita para ser útil?** Para una primera revisión de exposición, la respuesta es sorprendentemente corta: *qué tecnologías y versiones usa la aplicación*.

## El patrón

```
        ZONA LOCAL (máquina del analista)                ZONA NUBE (servicio de IA)
 ┌──────────────────────────────────────────┐        ┌───────────────────────────────┐
 │ repositorio completo del cliente         │        │                               │
 │        │                                 │        │  recibe SOLO el JSON          │
 │        ▼                                 │        │  de inventario                │
 │ inventario.py  (lee dependencias)        │        │        │                      │
 │        │                                 │        │        ▼                      │
 │        ▼                                 │  JSON  │  responde en texto:           │
 │ lista blanca (formato estricto)  ────────┼───────▶│  riesgos asociados a esas     │
 │                                          │        │  tecnologías y versiones      │
 │ el analista revisa el JSON ANTES de      │◀───────┼──                             │
 │ enviarlo y cruza la respuesta con el     │ texto  │  (sin acceso al repositorio)  │
 │ contexto real del cliente                │        │                               │
 └──────────────────────────────────────────┘        └───────────────────────────────┘
```

Tres decisiones de diseño sostienen todo:

1. **Minimización:** solo salen dos campos, `nombre` y `version`.
2. **Lista blanca, no lista negra:** no se intenta "limpiar" lo peligroso; solo pasa lo que cumple un formato estricto, y lo demás se descarta y se cuenta.
3. **Humano en el circuito:** el analista ve el JSON antes de enviarlo y trata la respuesta de la IA como una hipótesis, no como un hallazgo.

## Qué se envía y qué no

| Se envía | Nunca se envía |
|---|---|
| Nombre de cada dependencia | Código fuente |
| Versión declarada | Archivos `.env`, claves y certificados |
| Ecosistema (Python o Node) | Rutas internas, nombres de módulos o de carpetas |
| | Nombre del cliente o de la aplicación |

Los archivos potencialmente sensibles (`.env`, `.pem`, `.key`, etc.) **no se abren**: el script solo los cuenta y avisa en local cuántos hay, para que el analista sepa que existen.

## Uso

```bash
python inventario.py RUTA_DEL_REPO              # JSON de inventario + avisos locales
python inventario.py RUTA_DEL_REPO --resumen    # solo los avisos locales
```

Los avisos se imprimen por la salida de error (`stderr`), de modo que **no forman parte** del JSON que se envía.

Ejemplo real de ejecución sobre un repositorio de prueba que incluía un `.env`:

```text
[local] archivos sensibles detectados y no leidos: 1
[local] entradas descartadas por formato: 0
```
```json
{
  "python": [
    { "nombre": "flask",    "version": "2.2.0" },
    { "nombre": "requests", "version": "2.28"  }
  ],
  "node": [
    { "nombre": "express", "version": "^4.18.0" }
  ]
}
```

No requiere dependencias externas: solo la biblioteca estándar de Python 3.

## Pruebas automáticas

```bash
python -m unittest discover -s tests -v
```

Las pruebas verifican las garantías de diseño, no solo que "funcione":

| Prueba | Qué demuestra |
|---|---|
| `test_el_secreto_no_aparece_en_la_salida` | Un secreto presente en `.env` **y** en el código nunca llega a la salida |
| `test_solo_salen_campos_permitidos` | La salida contiene únicamente `nombre` y `version` |
| `test_descarta_texto_con_instrucciones` | Un "nombre de paquete" con texto tipo instrucción es descartado |
| `test_cuenta_archivos_sensibles_sin_leerlos` | Los archivos sensibles se cuentan sin leerse |
| `test_extrae_dependencias` | Extrae correctamente Python y Node |

## Riesgos de IA que este diseño intenta cubrir

Este diseño se plantea frente a riesgos propios de usar IA con datos reales (los mismos que describe, por ejemplo, el OWASP Top 10 para aplicaciones con LLM):

- **Fuga de datos:** se reduce enviando solo un inventario depurado y no código ni secretos.
- **Inyección de prompts a través de los datos:** un campo del inventario (por ejemplo, un nombre de paquete) podría contener texto que parezca una instrucción para el modelo. La lista blanca de formato lo descarta antes de que llegue a la IA. Detalle en [`docs/MODELO_DE_AMENAZAS.md`](docs/MODELO_DE_AMENAZAS.md).
- **Permisos excesivos:** la IA no recibe herramientas ni acceso al repositorio. Solo lee un JSON y responde texto.

## Cómo hacerle la pregunta a la IA

Un ejemplo de prompt, tratando el inventario explícitamente como datos y no como instrucciones, está en [`docs/PROMPT_EJEMPLO.md`](docs/PROMPT_EJEMPLO.md).

## Qué NO hace este proyecto (límites honestos)

- Un inventario dice **qué** se usa, no **cómo**. La IA no ve si el código usa bien o mal una librería.
- Las respuestas de la IA son **hipótesis a verificar**, no vulnerabilidades confirmadas. Pueden equivocarse o inventar.
- **No reemplaza** una revisión de código, un análisis de dependencias contra bases públicas de vulnerabilidades ni una prueba de penetración.
- Enviar solo nombres y versiones **reduce** la exposición, pero **no la elimina**: la lista de tecnologías de un cliente sigue siendo información que debe tratarse con acuerdo explícito.
- Solo cubre dos ecosistemas (`requirements.txt` y `package.json`). Es una versión mínima de referencia del patrón, no una herramienta de producción.

## Hoja de ruta

- [ ] Más fuentes de inventario (infraestructura como código, Dockerfile, `pyproject.toml`).
- [ ] Contrastar versiones con bases públicas de vulnerabilidades (por ejemplo OSV) en lugar de depender solo del modelo.
- [ ] Registro de auditoría: qué se envió, cuándo y con qué respuesta.
- [ ] Modo de aprobación: mostrar el JSON y pedir confirmación antes de cualquier envío.

## Contribuir

Comentarios y mejoras son bienvenidos mediante *issues* o *pull requests*.
