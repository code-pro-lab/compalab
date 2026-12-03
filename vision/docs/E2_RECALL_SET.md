# E2 — Paso 2: recall@0,5 con set etiquetado

**Estado:** herramientas preparadas; esperando las imágenes etiquetadas del set propio.

## Qué se va a medir

- **Recall@0,5** para personas y para caras: una detección cuenta como acierto si su caja tiene IoU ≥ 0,5 con una caja etiquetada.
- También se reporta precisión, TP/FP/FN y el veredicto según los umbrales del roadmap:
  - ≥ 0,70 → `confirmado`
  - 0,50–0,69 → `viable con ajustes`
  - < 0,50 → `no viable`
- Se mide por separado con **EfficientDet-Lite0** y **SSD MobileNetV2**. Las caras siempre usan BlazeFace short-range.

## Pasos (sin complicación)

1. Poné **30–50 fotos** (`.jpg` o `.png`, 1280×720) en `vision/labels/e2_set/images/`.
   - Incluí personas de frente, de perfil, con luz buena y mala, y algunas sin personas.
2. Generá el listado:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\vision\tools\New-E2LabelManifest.ps1
   ```
3. Copiá `vision/labels/e2_set/annotations.example.ndjson` a `annotations.ndjson` y completá una línea por foto con las cajas reales:
   ```json
   {"image_id":"persona_01.jpg","width":1280,"height":720,"persons":[{"x":420,"y":120,"w":260,"h":500}],"faces":[{"x":500,"y":160,"w":90,"h":110}]}
   ```
   - Usá `x,y,w,h` o `xmin,ymin,xmax,ymax`. Si no hay personas o caras, dejá `[]`.
4. Abrí `http://localhost:8083/eval.html`, presioná **Recargar set**, elegí el modelo y **Procesar set**. Después **Exportar predicciones**.
5. Repetí el paso 4 con el otro modelo. Quedan dos archivos, por ejemplo:
   - `vision-e2-recall-efficientdet-lite0.ndjson`
   - `vision-e2-recall-ssd-mobilenet-v2.ndjson`
6. Evaluá:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\vision\tools\Evaluate-E2Recall.ps1 `
     -Annotations .\vision\labels\e2_set\annotations.ndjson `
     -Predictions .\vision-e2-recall-efficientdet-lite0.ndjson,.\vision-e2-recall-ssd-mobilenet-v2.ndjson
   ```
   El informe se escribe en `vision/docs/E2_RECALL.md`.

## Notas

- Todo sigue siendo local: las imágenes no salen del navegador y no hay envíos al servidor.
- El set etiquetado queda documentado en el informe: cantidad de imágenes, clases, distancias y condiciones de luz.
- Después de cerrar este paso queda pendiente la estabilidad de `tracking_id` (mismo `tracking_id` para la misma persona entre frames consecutivos).
