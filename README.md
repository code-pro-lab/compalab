# Compalab

Compañeros virtuales con IA local: el server FastAPI habla con un core de IA que corre en la
misma máquina (Ollama), y la interfaz web consume el server.

## Estructura del repositorio

```
compalab/
├── backend/    # server FastAPI (módulos por dominio)
└── frontend/   # interfaz web (estructura inicial)
```

Cada carpeta tiene su propio README y su documentación:

- [backend/README.md](backend/README.md): instalación, configuración, uso y tests del server.
- [frontend/README.md](frontend/README.md): interfaz web.

## Comandos

Se ejecutan desde la raíz. Hace falta tener [uv](https://docs.astral.sh/uv/) y
[Node.js](https://nodejs.org/).

| Comando | Qué hace |
|---|---|
| `npm run setup` | Instala las dependencias (la primera vez) |
| `npm run dev` | Levanta el backend en `http://localhost:8000` y lo reinicia al guardar cambios |
| `npm run test` | Corre los tests |
| `npm run lint` | Revisa el estilo del código |

Para colaborar, leé primero la [guía de contribución](CONTRIBUTING.md).
