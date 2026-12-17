// Procesos de produccion (pm2). En desarrollo se usa npm run dev.
module.exports = {
  apps: [
    {
      name: "compalab-server",
      cwd: `${__dirname}/backend`,
      script: "uv",
      args: "run --no-dev uvicorn app.main:app --host 127.0.0.1 --port 8000",
      interpreter: "none",
    },
    {
      // Sirve el build del front (frontend/dist).
      name: "compalab-front",
      script: "serve",
      env: {
        PM2_SERVE_PATH: `${__dirname}/frontend/dist`,
        PM2_SERVE_HOST: "127.0.0.1",
        PM2_SERVE_PORT: 4173,
        PM2_SERVE_SPA: "true",
      },
    },
  ],
};
