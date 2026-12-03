# E2 — Paso 1: rendimiento formal (2026-12-01)

**Alcance:** solo rendimiento de detección de personas y caras. No cierra E2 completo: faltan recall@0.5 con set etiquetado y estabilidad de `tracking_id`.

## Qué se probó

- Modelos locales: `efficientdet-lite0` (personas, categoría `person`) + `blaze_face_short_range` (caras). MediaPipe Tasks Vision 0.10.32, Apache 2.0: abiertos, sin pago ni permiso especial; se conserva el aviso de licencia en el repositorio.
- Cámara real 1280×720; detección cada 3 frames; tracking por IoU.
- Backend declarado: `webgpu`. `deviceMemory` informado por el navegador: 4 GB; `hardwareConcurrency`: 6.
- Consentimientos: `camera = true`, `biometrics = false`, `document_ocr = false`.
- 3 corridas independientes de 1800 frames cada una, con warmup previo.
- Pruebas físicas reales de alcance: caras (BlazeFace short-range) ~1,4 m; personas con EfficientDet-Lite0 ~5 m; personas con SSD MobileNetV2 ~4,7 m (contraste documentado en `E2_CONTRASTE_SSD.md`).
- Validación: primera y última línea de cada `.ndjson` pasan `Validate-Observation.ps1` con 0 errores. Privacidad: `frames_leave_browser = false`, `fields_sent_to_server = []`, `server_payload_bytes = 0`.

**Nota:** el resumidor muestra `e2e_p50 = 0` porque incluye los frames sin inferencia (2 de cada 3). En la tabla se usa `e2e_infer`, calculado solo sobre frames con detección.

## Resultados

### Flujo y latencia end-to-end

| Corrida | Frames | Duración observada | FPS | Intervalo p50 / p95 | Frames caídos | e2e infer p50 / p95 |
|---|---:|---:|---:|---:|---:|---:|
| run1 | 1800 | 107,0 s | 15,72 | 32,11 / 144,74 ms | 1394 (77,4 %) | 108,20 / 117,10 ms |
| run2 | 1800 | 104,9 s | 17,12 | 32,06 / 128,05 ms | 1331 (73,9 %) | 107,70 / 114,50 ms |
| run3 | 1800 | 105,8 s | 16,63 | 32,11 / 128,94 ms | 1358 (75,4 %) | 106,90 / 119,59 ms |
| **Promedio** | 1800 | 105,9 s | **16,49** | 32,09 / 133,91 ms | 1361 (75,6 %) | **107,60 / 117,06 ms** |

### Modelos y recursos

| Corrida | Persons p50 / p95 | Faces p50 / p95 | Heap pico | Backend | Último frame |
|---|---:|---:|---:|---|---|
| run1 | 97,50 / 114,30 ms | 9,80 / 14,73 ms | 16,73 MB | webgpu | 2 personas, 2 caras |
| run2 | 98,70 / 106,32 ms | 9,80 / 11,90 ms | 16,51 MB | webgpu | 2 personas, 1 cara |
| run3 | 96,50 / 111,26 ms | 9,80 / 13,41 ms | 18,60 MB | webgpu | 2 personas, 1 cara |
| **Promedio** | **97,57 / 110,63 ms** | **9,80 / 13,35 ms** | 17,28 MB | webgpu | — |

Archivos: `vision-e2run1-2026-12-01T13-12-53-863Z.ndjson`, `vision-e2run2-2026-12-01T13-15-31-533Z.ndjson`, `vision-e2run3-2026-12-01T13-17-40-382Z.ndjson`.

## Contraste con umbrales aprobados

| Criterio | Umbral | Peor resultado | Estado |
|---|---|---:|---|
| FPS cámara 720p | ≥ 15 | 15,72 | OK |
| p95 detección personas | ≤ 200 ms | 114,30 ms | OK |
| p95 detección caras | ≤ 200 ms | 14,73 ms | OK |
| p95 e2e con inferencia | ≤ 200 ms | 119,59 ms | OK |
| Heap JS pico | ≤ 400 MB | 18,60 MB | OK |
| Ejecución local sin red | funciona | sin CDN/API | OK |
| Privacidad | 0 frames/textos enviados | 0 | OK |

## Recomendación del paso 1

Mantener `EfficientDet-Lite0` + `BlazeFace short-range` como línea base: cumple los umbrales con margen en latencia y memoria. El punto a mejorar no es latencia de modelo sino el flujo: hay muchos frames caídos y el FPS queda justo sobre el mínimo de 15.

Antes de cambiar de modelo, conviene medir si el coste viene de emitir un JSON por frame o de la detección de personas (~110 ms p95, mucho mayor que la de caras). Si se quiere más margen de FPS, el primer contraste recomendado es `SSD MobileNetV2` para personas, aceptando posible pérdida de recall.

## Veredicto

**Paso 1 (rendimiento formal): `viable`.**

**E2 completo: aún no cerrado.** Pendientes: recall/precisión@0,5 sobre set etiquetado documentado y verificación de estabilidad de `tracking_id`.
