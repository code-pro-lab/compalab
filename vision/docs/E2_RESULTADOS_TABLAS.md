# E2 — Tablas de resultados para el informe (2026-12-01)

## Descripción de los modelos y protocolo

| Modelo | Arquitectura | Entrada | Licencia | Rol |
|---|---|---|---|---|
| EfficientDet-Lite0 | EfficientNet-Lite0 + BiFPN | 320×320, COCO | Apache 2.0 | Baseline recomendado por MediaPipe; más preciso, más costoso. |
| SSD MobileNetV2 float32 | MobileNetV2 + SSD | 256×256, COCO | Apache 2.0 | Contraste; más rápido y liviano, con menor precisión según la documentación oficial. |

En ambos casos las caras se detectan con **BlazeFace short-range** (Apache 2.0). Todo se ejecuta localmente desde `vision/vendor/`, sin CDN ni API en runtime, con consentimiento solo de cámara y `frames_leave_browser = false`.

Se hicieron **3 corridas independientes por modelo**, de **1800 frames** cada una, sobre el portátil de gama media con cámara real 1280×720, backend `webgpu` y detección cada 3 frames. `e2e infer` excluye los frames sin inferencia (2 de cada 3).

Además se realizaron **pruebas físicas reales de alcance** con la cámara del equipo:

## Tabla 1 — Alcance físico observado

| Modelo | Función | Distancia observada |
|---|---|---:|
| BlazeFace short-range | Detección de caras | ~1,4 m |
| EfficientDet-Lite0 | Detección de personas | ~5 m |
| SSD MobileNetV2 | Detección de personas | ~4,7 m |

## Tabla 2 — Corridas individuales

| Corrida | Modelo | Frames | Duración | FPS | Intervalo p50/p95 | Frames caídos | Persons p50/p95 | Faces p50/p95 | e2e infer p50/p95 | Heap pico | Backend |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| run1 | EfficientDet-Lite0 | 1800 | 107,0 s | 15,72 | 32,11 / 144,74 ms | 1394 (77,4 %) | 97,50 / 114,30 ms | 9,80 / 14,73 ms | 108,20 / 117,10 ms | 16,73 MB | webgpu |
| run2 | EfficientDet-Lite0 | 1800 | 104,9 s | 17,12 | 32,06 / 128,05 ms | 1331 (73,9 %) | 98,70 / 106,32 ms | 9,80 / 11,90 ms | 107,70 / 114,50 ms | 16,51 MB | webgpu |
| run3 | EfficientDet-Lite0 | 1800 | 105,8 s | 16,63 | 32,11 / 128,94 ms | 1358 (75,4 %) | 96,50 / 111,26 ms | 9,80 / 13,41 ms | 106,90 / 119,59 ms | 18,60 MB | webgpu |
| run1c | SSD MobileNetV2 | 1800 | 85,4 s | 21,43 | 32,13 / 96,12 ms | 749 (41,6 %) | 66,60 / 71,90 ms | 8,90 / 11,81 ms | 76,10 / 86,57 ms | 20,65 MB | webgpu |
| run2cc | SSD MobileNetV2 | 1800 | 84,9 s | 21,43 | 32,14 / 96,07 ms | 735 (40,8 %) | 66,20 / 70,71 ms | 9,70 / 12,00 ms | 76,50 / 86,82 ms | 20,51 MB | webgpu |
| run3cc | SSD MobileNetV2 | 1800 | 84,9 s | 20,55 | 32,17 / 96,16 ms | 733 (40,7 %) | 65,50 / 71,42 ms | 9,15 / 11,02 ms | 74,95 / 82,24 ms | 26,51 MB | webgpu |

## Tabla 3 — Promedios por modelo

| Métrica | EfficientDet-Lite0 | SSD MobileNetV2 | Diferencia |
|---|---:|---:|---:|
| FPS promedio | 16,49 | 21,14 | +4,65 (+28,2 %) |
| Intervalo p95 | 133,91 ms | 96,12 ms | −37,79 ms |
| Frames caídos | 1361 (75,6 %) | 739 (41,1 %) | −622 (−34,5 p.p.) |
| Persons p50 / p95 | 97,57 / 110,63 ms | 66,10 / 71,34 ms | −31,47 / −39,29 ms |
| Faces p50 / p95 | 9,80 / 13,35 ms | 9,25 / 11,61 ms | −0,55 / −1,74 ms |
| e2e infer p50 / p95 | 107,60 / 117,06 ms | 75,85 / 85,21 ms | −31,75 / −31,85 ms |
| Heap pico promedio | 17,28 MB | 22,56 MB | +5,28 MB |

## Tabla 4 — Umbrales aprobados y resultado

| Criterio | Umbral | EfficientDet-Lite0 | SSD MobileNetV2 | ¿Aprueba? |
|---|---|---:|---:|---|
| FPS cámara 720p | ≥ 15 | 16,49 | 21,14 | Sí, ambos |
| p95 detección personas | ≤ 200 ms | 110,63 ms | 71,34 ms | Sí, ambos |
| p95 detección caras | ≤ 200 ms | 13,35 ms | 11,61 ms | Sí, ambos |
| p95 e2e con inferencia | ≤ 200 ms | 117,06 ms | 85,21 ms | Sí, ambos |
| Heap JS pico | ≤ 400 MB | 17,28 MB | 22,56 MB | Sí, ambos |
| Ejecución local y privacidad | sin CDN/API, 0 filtrados | OK | OK | Sí, ambos |

## E2 — Paso 2: revisión manual de calidad (2026-12-01)

Revisión visual del set de 61 imágenes (`vision/labels/e2_set/images/`). No se generaron cajas etiquetadas; se registró presencia/ausencia de detección por modelo.

- **EfficientDet-Lite0 (personas):** detectó personas correctamente en la mayoría de las imágenes. Sin fallos registrados en la revisión manual.
- **SSD MobileNetV2 (personas):** detectó personas correctamente en la mayoría de las imágenes, excepto **2 fallos**: `0037.jpg` y `0125.png`, ambas con personas muy cerca de la cámara (primer plano, gran tamaño en frame). Caso límite de proximidad/alta escala.
- **BlazeFace short-range (caras):** detectó caras en **todas** las imágenes donde existía al menos una cara. Sin fallos registrados.

Conclusión cualitativa: ambos detectores de personas son válidos para el caso de uso (personas a distancia normal de cámara); SSD MobileNetV2 mantiene su ventaja de rendimiento y solo falla en primer plano extremo, lo que no invalida la recomendación. BlazeFace short-range cumple el requisito de caras en todo el set.

## E2 — Paso 3: estabilidad de `tracking_id` (2026-12-01)

Prueba en vivo con cámara real (1280×720, backend WebGPU). Ambos modelos (EfficientDet-Lite0 y SSD MobileNetV2) mantuvieron el `tracking_id` estable mientras la persona permanecía frente a la cámara, incluso con movimiento lateral, cambios de escala y giro de cabeza. Al salir del encuadre y reingresar se asignó un nuevo ID (comportamiento esperado). Con dos personas presentes, al salir y reingresar una de ellas no se confundieron los IDs. BlazeFace short-range mantuvo el tracking de caras de forma consistente.

Conclusión: el emparejamiento por IoU cumple el requisito de estabilidad para el caso de uso de seguimiento en cámara fija.

## Veredicto

**Recomendación:** se recomienda adoptar **SSD MobileNetV2** como detector de personas por defecto en el equipo de gama media, y mantener **BlazeFace short-range** como detector de caras.

**Por qué:** SSD cumple todos los umbrales con mayor margen. Frente a EfficientDet-Lite0 mejora un 28 % el FPS, reduce 34 puntos porcentuales los frames caídos y baja cerca de un 35 % la latencia p95 de detección de personas, con un costo de memoria de solo 5 MB adicionales (22,56 MB frente al límite de 400 MB). El detector de caras es el mismo en ambos casos: BlazeFace short-range tuvo una latencia p95 de 13,35 ms con EfficientDet-Lite0 y de 11,61 ms con SSD MobileNetV2, siempre muy por debajo del umbral de 200 ms, con un alcance físico real de ~1,4 m. Por eso el cambio de modelo de personas no afecta la detección de caras.

**Condición:** la documentación oficial señala que SSD MobileNetV2 tiene menor precisión que EfficientDet-Lite0. Por eso falta medir recall@0,5 con un set etiquetado antes de cerrar E2. Si el recall queda por debajo de 0,50 se conserva EfficientDet-Lite0; entre 0,50 y 0,69 sería `viable con ajustes`; si es ≥ 0,70, SSD MobileNetV2 queda confirmado. En paralelo, si más adelante se requieren caras a mayor distancia, se puede evaluar BlazeFace full-range; con el alcance actual de ~1,4 m, short-range cumple.

**Veredicto:** `viable` para ambos modelos en el paso de rendimiento; se recomienda **SSD MobileNetV2 + BlazeFace short-range**, sujeto a la verificación de calidad pendiente.
