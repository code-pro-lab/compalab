# Frontend

Interfaz web en React + TypeScript, con Vite.

## Dónde va cada cosa

```
src/
├── pages/        # una carpeta por pantalla: Home/Home.tsx + Home.module.css
├── components/   # piezas reutilizables, con la misma estructura que pages
├── services/     # llamadas a la API
└── styles/       # estilos generales
```

Los pedidos a `/api` se reenvían al backend (ver `vite.config.ts`), así que en el código se
usa `/api/...`, sin el host.
