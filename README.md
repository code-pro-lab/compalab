# Compalab

Compañeros virtuales con IA que corre en la propia máquina.

## Empezar

Necesitás [uv](https://docs.astral.sh/uv/), [Node.js](https://nodejs.org/) y
[Ollama](https://ollama.com/).

```bash
git clone git@github.com:code-pro-lab/compalab.git
cd compalab
cp backend/.env.example backend/.env
ollama pull qwen3.5:4b
npm run setup
npm run dev
```

- Web: `http://localhost:5173`
- API: `http://localhost:8000` (documentación en `/api/docs`)

## Comandos

Se ejecutan siempre desde la raíz.

| Desarrollo | Qué hace |
|---|---|
| `npm run setup` | Instala las dependencias |
| `npm run dev` | Levanta back y front, y los actualiza al guardar cambios |
| `npm run dev:back` / `npm run dev:front` | Levanta uno solo |
| `npm run test` | Corre los tests |
| `npm run lint` | Revisa el estilo del código |

| Producción | Qué hace |
|---|---|
| `npm run host` | Compila el front y levanta los servicios, o los recarga si ya estaban corriendo |
| `npm run host:update` | Trae los cambios de `main`, detiene todo, instala, compila y vuelve a levantar |
| `npm run host:stop` | Los detiene |
| `npm run host:logs` | Muestra los logs en vivo |

Los de producción usan [pm2](https://pm2.keymetrics.io/), que mantiene los servicios
corriendo aunque se cierre la terminal. Se instala una sola vez: `npm install -g pm2`.

Si `host:update` falla a la mitad, los servicios quedan detenidos: corregí el error y
volvé a ejecutarlo, o levantá la versión actual con `npm run host`.

### Primera vez en el host

En un clon dedicado a producción (no se trabaja ahí):

```bash
cp backend/.env.example backend/.env   # completar con los valores de producción
npm --prefix frontend ci
uv --directory backend sync --frozen --no-dev
npm run host
pm2 save
```

Si el host se reinicia, `pm2 resurrect` vuelve a levantar lo guardado.

## Más información

- [Backend](backend/README.md)
- [Frontend](frontend/README.md)
- [Guía de contribución](CONTRIBUTING.md)
