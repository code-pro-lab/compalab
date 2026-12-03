# Genera un .docx con las tablas comparativas de E2 (EfficientDet-Lite0 vs SSD MobileNetV2).
# Datos fijos al 2026-12-01. Requiere Word instalado (COM). Sin dependencias externas.
$ErrorActionPreference = 'Stop'

$out = Join-Path (Get-Location) 'vision\docs\E2_RESULTADOS_TABLAS.docx'

$headers0 = @('Modelo', 'Arquitectura', 'Entrada', 'Licencia', 'Rol')
$rows0 = @(
    @('EfficientDet-Lite0', 'EfficientNet-Lite0 + BiFPN', '320x320, COCO', 'Apache 2.0', 'Baseline recomendado por MediaPipe; mas preciso, mas costoso.'),
    @('SSD MobileNetV2 float32', 'MobileNetV2 + SSD', '256x256, COCO', 'Apache 2.0', 'Contraste; mas rapido y liviano, con menor precision segun documentacion oficial.')
)

$headersR = @('Modelo', 'Funcion', 'Distancia observada')
$rowsR = @(
    @('BlazeFace short-range', 'Deteccion de caras', '~1,4 m'),
    @('EfficientDet-Lite0', 'Deteccion de personas', '~5 m'),
    @('SSD MobileNetV2', 'Deteccion de personas', '~4,7 m')
)

$headers1 = @('Corrida', 'Modelo', 'Frames', 'Duracion', 'FPS', 'Int p50/p95 ms', 'Caidos', 'Persons p50/p95 ms', 'Faces p50/p95 ms', 'e2e infer p50/p95 ms', 'Heap pico', 'Backend')
$rows1 = @(
    @('run1', 'EfficientDet-Lite0', '1800', '107,0 s', '15,72', '32,11 / 144,74', '1394 (77,4 %)', '97,50 / 114,30', '9,80 / 14,73', '108,20 / 117,10', '16,73 MB', 'webgpu'),
    @('run2', 'EfficientDet-Lite0', '1800', '104,9 s', '17,12', '32,06 / 128,05', '1331 (73,9 %)', '98,70 / 106,32', '9,80 / 11,90', '107,70 / 114,50', '16,51 MB', 'webgpu'),
    @('run3', 'EfficientDet-Lite0', '1800', '105,8 s', '16,63', '32,11 / 128,94', '1358 (75,4 %)', '96,50 / 111,26', '9,80 / 13,41', '106,90 / 119,59', '18,60 MB', 'webgpu'),
    @('run1c', 'SSD MobileNetV2', '1800', '85,4 s', '21,43', '32,13 / 96,12', '749 (41,6 %)', '66,60 / 71,90', '8,90 / 11,81', '76,10 / 86,57', '20,65 MB', 'webgpu'),
    @('run2cc', 'SSD MobileNetV2', '1800', '84,9 s', '21,43', '32,14 / 96,07', '735 (40,8 %)', '66,20 / 70,71', '9,70 / 12,00', '76,50 / 86,82', '20,51 MB', 'webgpu'),
    @('run3cc', 'SSD MobileNetV2', '1800', '84,9 s', '20,55', '32,17 / 96,16', '733 (40,7 %)', '65,50 / 71,42', '9,15 / 11,02', '74,95 / 82,24', '26,51 MB', 'webgpu')
)

$headers2 = @('Metrica', 'EfficientDet-Lite0', 'SSD MobileNetV2', 'Diferencia')
$rows2 = @(
    @('FPS promedio', '16,49', '21,14', '+4,65 (+28,2 %)'),
    @('Intervalo p95', '133,91 ms', '96,12 ms', '-37,79 ms'),
    @('Frames caidos', '1361 (75,6 %)', '739 (41,1 %)', '-622 (-34,5 p.p.)'),
    @('Persons p50 / p95', '97,57 / 110,63 ms', '66,10 / 71,34 ms', '-31,47 / -39,29 ms'),
    @('Faces p50 / p95', '9,80 / 13,35 ms', '9,25 / 11,61 ms', '-0,55 / -1,74 ms'),
    @('e2e infer p50 / p95', '107,60 / 117,06 ms', '75,85 / 85,21 ms', '-31,75 / -31,85 ms'),
    @('Heap pico promedio', '17,28 MB', '22,56 MB', '+5,28 MB')
)

$headers3 = @('Criterio', 'Umbral', 'EfficientDet-Lite0', 'SSD MobileNetV2', 'Aprueba')
$rows3 = @(
    @('FPS camara 720p', '>= 15', '16,49', '21,14', 'Si, ambos'),
    @('p95 deteccion personas', '<= 200 ms', '110,63 ms', '71,34 ms', 'Si, ambos'),
    @('p95 deteccion caras', '<= 200 ms', '13,35 ms', '11,61 ms', 'Si, ambos'),
    @('p95 e2e con inferencia', '<= 200 ms', '117,06 ms', '85,21 ms', 'Si, ambos'),
    @('Heap JS pico', '<= 400 MB', '17,28 MB', '22,56 MB', 'Si, ambos'),
    @('Ejecucion local y privacidad', 'sin CDN/API, 0 filtrados', 'OK', 'OK', 'Si, ambos')
)

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$doc = $null

function Add-WordTable($document, $selection, $headers, $rows) {
    $table = $document.Tables.Add($selection.Range, $rows.Count + 1, $headers.Count)
    $table.Borders.Enable = 1
    $table.AutoFitBehavior(2)
    $table.Range.Font.Name = 'Calibri'
    $table.Range.Font.Size = 8
    for ($i = 0; $i -lt $headers.Count; $i++) {
        $table.Cell(1, $i + 1).Range.Text = [string]$headers[$i]
    }
    $table.Rows.Item(1).Range.Bold = 1
    for ($r = 0; $r -lt $rows.Count; $r++) {
        for ($c = 0; $c -lt $headers.Count; $c++) {
            $table.Cell($r + 2, $c + 1).Range.Text = [string]$rows[$r][$c]
        }
    }
    $selection.EndKey(6) | Out-Null
    $selection.TypeParagraph()
}

function Add-SectionTitle($selection, $text) {
    $selection.Font.Bold = $true
    $selection.Font.Size = 12
    $selection.TypeText($text)
    $selection.Font.Bold = $false
    $selection.Font.Size = 10
    $selection.TypeParagraph()
}

try {
    $doc = $word.Documents.Add()
    $sel = $word.Selection

    $sel.Font.Bold = $true
    $sel.Font.Size = 16
    $sel.TypeText('E2 - Resultados de rendimiento para el informe')
    $sel.TypeParagraph()
    $sel.Font.Bold = $false
    $sel.Font.Size = 10
    $sel.TypeText('Fecha: 2026-12-01. Camara real 1280x720, backend webgpu, deteccion cada 3 frames, 1800 frames por corrida, consentimiento solo de camara.')
    $sel.TypeParagraph()
    $sel.TypeText('Se hicieron 3 corridas independientes por modelo. e2e infer excluye los frames sin inferencia (2 de cada 3). Todo se ejecuta localmente desde vision/vendor/, sin CDN ni API en runtime; frames_leave_browser = false.')
    $sel.TypeParagraph()
    $sel.TypeText('Pruebas fisicas reales de alcance: BlazeFace short-range ~1,4 m para caras; EfficientDet-Lite0 ~5 m y SSD MobileNetV2 ~4,7 m para personas.')
    $sel.TypeParagraph()
    $sel.TypeParagraph()

    Add-SectionTitle $sel 'Tabla 0 - Modelos evaluados'
    Add-WordTable $doc $sel $headers0 $rows0

    Add-SectionTitle $sel 'Tabla 1 - Alcance fisico observado (pruebas reales)'
    Add-WordTable $doc $sel $headersR $rowsR

    Add-SectionTitle $sel 'Tabla 2 - Corridas individuales'
    Add-WordTable $doc $sel $headers1 $rows1

    Add-SectionTitle $sel 'Tabla 3 - Promedios por modelo'
    Add-WordTable $doc $sel $headers2 $rows2

    Add-SectionTitle $sel 'Tabla 4 - Umbrales aprobados'
    Add-WordTable $doc $sel $headers3 $rows3

    Add-SectionTitle $sel 'Veredicto'
    $sel.TypeText('Recomendacion: se recomienda adoptar SSD MobileNetV2 como detector de personas por defecto en el equipo de gama media, y mantener BlazeFace short-range como detector de caras.')
    $sel.TypeParagraph()
    $sel.TypeText('Por que: SSD cumple todos los umbrales con mayor margen. Frente a EfficientDet-Lite0 mejora un 28 % el FPS, reduce 34 puntos porcentuales los frames caidos y baja cerca de un 35 % la latencia p95 de deteccion de personas, con un coste de memoria de solo 5 MB adicionales (22,56 MB frente al limite de 400 MB). El detector de caras es el mismo en ambos casos: BlazeFace short-range tuvo una latencia p95 de 13,35 ms con EfficientDet-Lite0 y de 11,61 ms con SSD MobileNetV2, siempre muy por debajo del umbral de 200 ms, con un alcance fisico real de ~1,4 m. Por eso el cambio de modelo de personas no afecta la deteccion de caras.')
    $sel.TypeParagraph()
    $sel.TypeText('Condicion: la documentacion oficial senala que SSD MobileNetV2 tiene menor precision que EfficientDet-Lite0. Por eso falta medir recall@0,5 con un set etiquetado antes de cerrar E2. Si el recall queda por debajo de 0,50 se conserva EfficientDet-Lite0; entre 0,50 y 0,69 seria viable con ajustes; si es mayor o igual a 0,70, SSD queda confirmado. Si mas adelante se requieren caras a mayor distancia, se puede evaluar BlazeFace full-range; con el alcance actual de ~1,4 m, short-range cumple.')
    $sel.TypeParagraph()
    $sel.TypeText('Veredicto: viable para ambos modelos en el paso de rendimiento; se recomienda SSD MobileNetV2 + BlazeFace short-range, sujeto a la verificacion de calidad pendiente.')
    $sel.TypeParagraph()

    $sel.TypeText('Nota: ambos modelos son Apache 2.0 (abiertos, sin pago ni permiso especial). El cierre total de E2 aun requiere recall@0,5 con set etiquetado y estabilidad de tracking_id.')

    $doc.SaveAs2($out, 16)
    Write-Output "WORD_OK: $out"
} finally {
    if ($doc) { $doc.Close(0) | Out-Null }
    $word.Quit() | Out-Null
}
