# Análisis local, IA solo con inventario

Patrón simple para usar modelos de lenguaje en el análisis de seguridad de una aplicación sin entregarles el código ni los secretos del cliente.

## Idea

Se separa el trabajo en dos zonas:

- **Zona local (máquina del analista):** repositorio completo, lectura de archivos de dependencias y generación del inventario en JSON.
- **Zona nube (servicio de IA):** recibe solo el JSON de inventario y responde qué riesgos suelen asociarse a esas tecnologías y versiones.

```
repositorio -> inventario.py -> JSON -> IA -> hallazgos a revisar
```

## Qué se envía y qué no

| Se envía | No se envía |
|---|---|
| Nombre de cada dependencia | Código fuente |
| Versión declarada | Archivos `.env` y secretos |
| Ecosistema (Python o Node) | Rutas internas o nombres de módulos |
| | Nombre del cliente |

## Uso

```bash
python inventario.py RUTA_DEL_REPO
```

Lee `requirements.txt` y `package.json`. No abre código fuente, no lee `.env` y no hace llamadas de red.

Ejemplo de salida sobre un repositorio de prueba:

```json
{
  "python": [
    {"nombre": "flask", "version": "2.2.0"},
    {"nombre": "requests", "version": "2.28"}
  ],
  "node": [
    {"nombre": "express", "version": "^4.18.0"}
  ]
}
```

## Límites

- Un inventario dice qué se usa, no cómo. Las respuestas de la IA son hipótesis para revisar, no hallazgos confirmados.
- No reemplaza una revisión de código ni una prueba de penetración.
- Enviar solo nombres y versiones reduce lo que se expone, pero no lo elimina: conviene tener acuerdo explícito con el cliente y revisar el JSON antes de enviarlo.

## Próximos pasos

- Más fuentes de inventario (por ejemplo archivos de infraestructura).
- Contrastar versiones con bases públicas de vulnerabilidades.
- Registrar qué se envió en cada consulta.

Autor: Víctor Marín
