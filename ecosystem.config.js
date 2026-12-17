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
  ],
};
