# Arquitectura de Compalab

Cómo se conectan las piezas del proyecto y cómo viaja un turno, tal como está hoy.
La estructura archivo por archivo vive en el [README](../README.md#estructura).

## Componentes

```mermaid
flowchart TD
    Cliente[Cliente HTTP]

    subgraph API["API · app/aplicacion.py"]
        Turno["POST /turno"]
        Auditoria["GET /auditoria"]
    end

    Servicio["ServicioTurnos · app/servicio.py"]
    Historial["HistorialConversaciones · app/historial.py"]
    Modelo["ClienteOllama · app/llm.py"]
    Prompt["PROMPT_SISTEMA · app/prompts.py"]
    Repositorio["RepositorioTickets · app/repositorio.py"]

    Ollama[("Ollama")]
    SQLite[("SQLite · auditoria.db")]

    Cliente --> Turno
    Cliente --> Auditoria

    Turno --> Servicio
    Auditoria --> Repositorio

    Servicio --> Modelo
    Servicio --> Historial
    Servicio --> Repositorio

    Modelo --> Prompt
    Modelo --> Ollama
    Repositorio --> SQLite
```

`app/main.py` es el punto de entrada: lee la configuración y arma estas piezas
para construir `app`.

## Capas

| Capa | Archivos | Rol |
|------|----------|-----|
| Entrada | `main.py`, `aplicacion.py` | Configuran dependencias y exponen las rutas |
| Dominio | `servicio.py`, `historial.py` | Resuelven un turno y guardan la conversación |
| Integraciones | `llm.py`, `prompts.py` | Hablan con Ollama y definen el comportamiento del compañero |
| Persistencia | `repositorio.py` | Registran tickets y auditoría en SQLite |
| Soporte | `config.py`, `esquemas.py` | Configuración de entorno y contratos de la API |

## Flujo de un turno

```mermaid
sequenceDiagram
    participant C as Cliente
    participant A as API · /turno
    participant S as ServicioTurnos
    participant M as ClienteOllama
    participant H as Historial
    participant R as Repositorio

    C->>A: POST /turno
    A->>S: procesar(id_usuario, texto)
    S->>M: decidir(texto, historial)
    M-->>S: Decision
    S->>H: agregar mensajes (user, assistant)

    alt herramienta = crear_ticket
        S->>R: crear_ticket(id_usuario)
        R-->>S: T-001
        S->>H: limpiar(id_usuario)
        S-->>A: RespuestaTurno con ticket_id
    else sin herramienta
        S-->>A: RespuestaTurno con respuesta
    end

    A-->>C: 200
```

## Decisión de herramienta

```mermaid
flowchart TD
    Inicio([Mensaje del usuario]) --> Decidir["Modelo decide"]
    Decidir --> Historial["Guardar mensajes en el historial"]
    Historial --> Pregunta{"¿herramienta = crear_ticket?"}
    Pregunta -- sí --> Ticket["Crear ticket en SQLite"]
    Ticket --> Limpiar["Limpiar historial del usuario"]
    Limpiar --> ConTicket["Responder con ticket_id"]
    Pregunta -- no --> SinTicket["Responder solo el texto"]
```

## Errores

| Situación | Respuesta |
|-----------|-----------|
| Entrada inválida en `/turno` (campo faltante o vacío) | `422` |
| Fallo al comunicarse con Ollama o JSON inválido del modelo | `503` |

`ClienteOllama` traduce ambos casos a `ErrorModelo`, y la ruta `/turno` los
convierte en `503`.

## Alcance actual

- Hay **un solo compañero virtual**: un único `PROMPT_SISTEMA` y un único
  `ServicioTurnos`. No existe todavía un registro de compañeros ni un alta de
  nuevos.
- El historial vive en memoria del proceso, con un límite de mensajes por usuario.
- Los tickets y la auditoría se guardan en un archivo SQLite local.
