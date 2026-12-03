# E2 — Contraste SSD MobileNetV2 vs EfficientDet-Lite0

**Estado:** preparado, esperando 3 corridas reales. No reemplaza el informe del baseline (`E2_RENDIMIENTO.md`).

## Variante preparada

- Modelo: `ssd_mobilenet_v2_float32.tflite`, 256×256, Apache 2.0.
- Local en `vision/vendor/models/`; sin descarga en runtime.
- Selector en `index.html`: **Modelo de personas → SSD MobileNetV2 float32 (contraste)**.
- `observations.persons[].source_model` debe salir `ssd-mobilenet-v2`.
- Caras, resolución, consentimiento y frecuencia de detección quedan iguales que en el baseline.
- Pruebas físicas reales de alcance: BlazeFace short-range detecta caras hasta ~1,4 m; EfficientDet-Lite0 detecta personas hasta ~5 m; SSD MobileNetV2 hasta ~4,7 m.

## Protocolo (idéntico al baseline)

1. Abrir `http://localhost:8083/index.html` (Ctrl+F5 si la página se ve vieja).
2. Elegir **SSD MobileNetV2 float32 (contraste)** en el selector.
3. Tildar solo **Cámara**, guardar consentimiento, iniciar cámara.
4. Esperar ~5 s de warmup.
5. Capturar hasta **1800 frames** y exportar:
   - `vision-e2-ssd-run1.ndjson`
   - `vision-e2-ssd-run2.ndjson`
   - `vision-e2-ssd-run3.ndjson`
6. Enviar los 3 archivos para resumirlos y comparar.

## Resultados (3 corridas por modelo)

| Métrica | Baseline EfficientDet-Lite0 | SSD MobileNetV2 | Diferencia |
|---|---:|---:|---:|
| FPS promedio | 16,49 | 21,14 | +4,65 (+28,2 %) |
| Intervalo p95 | 133,91 ms | 96,12 ms | −37,79 ms |
| Frames caídos | 1361 (75,6 %) | 739 (41,1 %) | −622 (−34,5 p.p.) |
| Persons p50 / p95 | 97,57 / 110,63 ms | 66,10 / 71,34 ms | −31,47 / −39,29 ms |
| Faces p50 / p95 | 9,80 / 13,35 ms | 9,25 / 11,61 ms | −0,55 / −1,74 ms |
| e2e infer p50 / p95 | 107,60 / 117,06 ms | 75,85 / 85,21 ms | −31,75 / −31,85 ms |
| Heap pico promedio | 17,28 MB | 22,56 MB | +5,28 MB |
| Veredicto paso 1 | viable | viable | SSD con más margen |

Archivos SSD: `vision-e2run1c-2026-12-01T14-07-11-282Z.ndjson`, `vision-e2run2cc-2026-12-01T14-23-39-418Z.ndjson`, `vision-e2run3cc-2026-12-01T14-25-45-762Z.ndjson`. Los tres tienen `source_model = ssd-mobilenet-v2` y validan 0 errores.

## Criterio de decisión y veredicto

- SSD mejora FPS y reduce frames caídos, y mantiene la detección visible en las corridas reales (~1–2 personas por frame).
- Conviene **SSD MobileNetV2 como modelo por defecto** en gama media, sujeto a confirmar recall@0,5 con set etiquetado: la documentación oficial lo describe como menos preciso que EfficientDet-Lite0.
- Si el recall cae por debajo de 0,50, se conserva EfficientDet-Lite0; entre 0,50 y 0,69 sería `viable con ajustes`; ≥ 0,70 confirma la adopción.
- En ambos casos se conserva el gate de licencia: Apache 2.0, sin pago ni permiso especial.
