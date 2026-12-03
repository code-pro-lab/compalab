# Privacidad y consentimiento — borrador v1

Estado: propuesta para E0. Debe aprobarse antes de habilitar `getUserMedia`.
Contrato asociado: `schemas/observacion.v1.schema.json` (campo `privacy`).

## Principio

El frame, sus recortes, landmarks, texto OCR y cualquier embedding se procesan y se descartan **en el navegador**. Hacia el servidor solo viaja telemetría agregada sin información identificatoria ni contenido.

## Mapa de datos

| Dato | Dónde se procesa | Se persiste | Viaja al servidor |
|---|---|---|---|
| Frame de cámara (`<video>` / canvas) | Navegador | No, se descarta por frame | **No** |
| Recorte de rostro / documento | Navegador | No | **No** |
| Landmarks faciales / de manos | Navegador | No | **No** |
| `raw_text` del OCR y campos | Navegador | Solo en la sesión, `contains_pii: true` | **No** |
| Expresión / gesto (etiqueta + confianza) | Navegador | No | **No** |
| `session_id_hash` (hash irreversible del id de sesión) | Navegador | Sí, en el payload | Sí |
| Métricas de FPS, latencia, heap, backend | Navegador | Sí | Sí |
| Códigos de error (`camera_denied`, `decoder_null`, etc.) | Navegador | Sí, sin mensajes libres | Sí |
| Versión del consentimiento y `device_class` | Navegador | Sí | Sí |

`fields_sent_to_server` del esquema es la lista blanca. Cualquier campo nuevo requiere actualizar juntos el esquema, este documento y el test de intercepción de red.

## Consentimiento

Modal **antes** de pedir permiso de cámara, con tres toggles independientes, todos apagados por defecto y sin casillas pre-marcadas:

1. **Cámara** — necesario para cualquier función de visión.
2. **Biometría facial** — habilita landmarks y expresiones. Si se rechaza, el pipeline detecta caras como cajas pero no calcula `landmarks` ni `expression`.
3. **Lectura de documentos** — habilita OCR. Si se rechaza, no se ejecuta Tesseract y `documents` queda vacío.

Texto mínimo del aviso: *"El procesamiento ocurre en tu dispositivo. No enviamos imágenes, rostros ni textos de tus documentos. Solo enviamos métricas anónimas de rendimiento. Podés revocar el permiso cerrando la sesión."*

Registro: `session.consent` guarda `version`, `ts` y los tres booleanos. Cada cambio de consentimiento recarga la configuración del pipeline y se registra con una nueva versión de sesión.

## Revocación y retención

- Cerrar la sesión o destildar una capacidad detiene esa etapa en el próximo frame y limpia buffers del navegador.
- No hay grabación de vídeo ni almacenamiento de frames en `localStorage`, `IndexedDB` ni caché.
- La telemetría enviada se retiene según la política del servidor; no contiene datos que permitan reconstruir una imagen.

## Verificación (DoD de E1)

Con Playwright se interceptan todas las peticiones salientes durante una corrida de 60 s con las tres capacidades activas y se comprueba que:

- ningún `request.postData` contenga `data:image`, base64 de frame, `raw_text`, `landmarks` ni campos de documento;
- el payload máximo por envío esté por debajo del declarado en `privacy.server_payload_bytes`;
- con `biometrics: false`, no aparezcan las claves `landmarks` ni `expression` en el JSON;
- con `document_ocr: false`, `observations.documents` esté vacío y no se haya cargado `spa.traineddata.gz`.

Si cualquiera de estas comprobaciones falla, el veredicto global es `no viable` según los umbrales del roadmap.
