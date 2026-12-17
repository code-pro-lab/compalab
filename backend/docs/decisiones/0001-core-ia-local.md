# 0001 · Core de IA local: Ollama

- **Fecha:** 2026-12-15
- **Issue:** #31 «Entorno y core de IA local»

## Contexto

El proyecto necesita un core de IA que corra en la misma máquina que el server, escuchando
sólo en localhost, para que cualquiera del equipo levante todo sin depender de servicios
externos. El issue pide elegir uno, instalarlo y que el server sea su único cliente.

## Decisión

Usar **Ollama** como core de IA local, en `http://localhost:11434`, y hablarle por HTTP desde
`backend/app/modules/ia/ia_client.py`.

## Motivo

- Instalación simple y multiplataforma, con `ollama serve` y `ollama pull <modelo>`.
- Expone una API HTTP local con chat y listado de modelos.
- Los modelos se administran aparte del código: se cambia de modelo sin tocar el server.
- Se integra bien con `uv`/FastAPI y es fácil de simular en tests.

## Alternativas consideradas

- **llama.cpp server**: más control sobre la quantización y el binario, pero hay que bajar y
  configurar el modelo a mano.
- **LM Studio**: cómodo en escritorio, pero es una aplicación gráfica poco apta para una
  máquina sin interfaz.

## Consecuencias

- Hay que tener Ollama corriendo para usar la IA real; sin él, el modo
  `IA_FAKE_RESPONSES=true` permite seguir probando el server.
- Los modelos ocupan disco y se descargan aparte del repositorio.
- Si más adelante se cambia el core, sólo debe cambiar la implementación de `ia_client` y la
  URL `IA_BASE_URL`; el resto del server no depende de Ollama.
