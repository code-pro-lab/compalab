# Validador estructural sin dependencias para schemas/observacion.v1.schema.json.
# Uso: powershell -ExecutionPolicy Bypass -File vision\tools\Validate-Observation.ps1 [-Path ruta.json]
param(
    [string]$Path = (Join-Path $PSScriptRoot '..\schemas\ejemplo.v1.json')
)

$errors = [System.Collections.Generic.List[string]]::new()
function Check([bool]$condition, [string]$message) {
    if (-not $condition) { $errors.Add($message) }
}
function Has-Prop($obj, [string]$name) {
    return ($null -ne $obj -and $obj.PSObject.Properties.Name -contains $name)
}
function Is-Number($value) {
    return ($value -is [int] -or $value -is [long] -or $value -is [double] -or $value -is [decimal])
}
function Is-InRange01($value) {
    return (Is-Number $value) -and $value -ge 0 -and $value -le 1
}

if (-not (Test-Path $Path)) {
    Write-Error "No se encontro el archivo: $Path"
    exit 1
}

try {
    $data = Get-Content -Raw -Encoding UTF8 -Path $Path | ConvertFrom-Json
} catch {
    Write-Error "JSON invalido en $Path : $($_.Exception.Message)"
    exit 1
}

foreach ($key in @('schema_version', 'status', 'session', 'frame', 'telemetry', 'privacy', 'observations')) {
    Check (Has-Prop $data $key) "falta clave raiz: $key"
}

Check ($data.schema_version -eq '1.0.0') "schema_version esperado '1.0.0', se recibio '$($data.schema_version)'"
Check (@('ok', 'partial', 'error') -contains $data.status) "status invalido: '$($data.status)'"

$session = $data.session
$consent = $session.consent
Check (Has-Prop $session 'session_id' -and -not [string]::IsNullOrWhiteSpace($session.session_id)) 'session.session_id vacio o ausente'
Check (Has-Prop $session 'started_at' -and -not [string]::IsNullOrWhiteSpace($session.started_at)) 'session.started_at ausente'
Check (Has-Prop $consent 'version' -and -not [string]::IsNullOrWhiteSpace($consent.version)) 'consent.version ausente'
Check (Has-Prop $consent 'ts' -and -not [string]::IsNullOrWhiteSpace($consent.ts)) 'consent.ts ausente'
foreach ($flag in @('camera', 'biometrics', 'document_ocr')) {
    Check (Has-Prop $consent $flag -and $consent.$flag -is [bool]) "consent.$flag debe ser booleano"
}

$frame = $data.frame
Check (Is-Number $frame.timestamp_ms) 'frame.timestamp_ms debe ser numero'
Check (Is-Number $frame.width -and $frame.width -gt 0) 'frame.width invalido'
Check (Is-Number $frame.height -and $frame.height -gt 0) 'frame.height invalido'
Check (@('camera', 'image') -contains $frame.source) "frame.source invalido: '$($frame.source)'"

$telemetry = $data.telemetry
foreach ($key in @('fps', 'frame_interval_ms', 'dropped_frames', 'inference_ms', 'resources', 'e2e_ms')) {
    Check (Has-Prop $telemetry $key) "falta telemetry.$key"
}
Check (Is-Number $telemetry.fps -and $telemetry.fps -ge 0) 'telemetry.fps invalido'
Check (Is-Number $telemetry.e2e_ms -and $telemetry.e2e_ms -ge 0) 'telemetry.e2e_ms invalido'
Check (Is-Number $telemetry.frame_interval_ms.p50 -and Is-Number $telemetry.frame_interval_ms.p95) 'frame_interval_ms p50/p95 invalidos'
Check (Is-Number $telemetry.dropped_frames -and $telemetry.dropped_frames -ge 0) 'dropped_frames invalido'
Check (@('webgpu', 'webgl', 'wasm-simd', 'cpu', 'unknown') -contains $telemetry.resources.backend) 'resources.backend invalido'
Check (Is-Number $telemetry.resources.heap_used_mb -and Is-Number $telemetry.resources.heap_peak_mb) 'resources.heap invalido'
if ($null -ne $telemetry.inference_ms) {
    foreach ($stage in $telemetry.inference_ms.PSObject.Properties) {
        Check (Is-Number $stage.Value.p50 -and Is-Number $stage.Value.p95) "inference_ms.$($stage.Name) p50/p95 invalidos"
    }
}

$privacy = $data.privacy
Check ($privacy.frames_leave_browser -eq $false) 'frames_leave_browser debe ser false'
$allowed = @('schema_version', 'session_id_hash', 'timestamps', 'telemetry', 'error_codes', 'consent_version', 'device_class')
Check ($null -ne $privacy.fields_sent_to_server) 'fields_sent_to_server ausente'
if ($null -ne $privacy.fields_sent_to_server) {
    foreach ($field in $privacy.fields_sent_to_server) {
        Check ($allowed -contains $field) "campo no permitido en fields_sent_to_server: '$field'"
    }
}
Check (Is-Number $privacy.server_payload_bytes -and $privacy.server_payload_bytes -ge 0) 'server_payload_bytes invalido'

$observations = $data.observations
foreach ($key in @('persons', 'faces', 'hands', 'documents')) {
    Check (Has-Prop $observations $key) "falta observations.$key"
}

function Test-Detection($item, [string]$where) {
    Check (Has-Prop $item 'bbox') "$where : falta bbox"
    foreach ($k in @('xmin', 'ymin', 'xmax', 'ymax')) {
        Check (Is-Number $item.bbox.$k -and $item.bbox.$k -ge 0) "$where : bbox.$k invalido"
    }
    Check (Is-InRange01 $item.confidence) "$where : confidence fuera de [0,1]"
}

$persons = @($observations.persons)
for ($i = 0; $i -lt $persons.Count; $i++) {
    Test-Detection $persons[$i] "persons[$i]"
}

$faceLabels = @('neutral', 'happy', 'sad', 'angry', 'surprise', 'fear', 'disgust', 'uncertain')
$faces = @($observations.faces)
for ($i = 0; $i -lt $faces.Count; $i++) {
    $face = $faces[$i]
    Test-Detection $face "faces[$i]"
    if (Has-Prop $face 'expression') {
        Check ($faceLabels -contains $face.expression.label) "faces[$i].expression.label invalido"
        Check (Is-InRange01 $face.expression.confidence) "faces[$i].expression.confidence invalido"
    }
}

$gestureLabels = @('open_palm', 'fist', 'point', 'thumbs_up', 'unknown')
$hands = @($observations.hands)
for ($i = 0; $i -lt $hands.Count; $i++) {
    $hand = $hands[$i]
    Test-Detection $hand "hands[$i]"
    if (Has-Prop $hand 'handedness') {
        Check (@('left', 'right', 'unknown') -contains $hand.handedness) "hands[$i].handedness invalido"
    }
    if (Has-Prop $hand 'gesture') {
        Check ($gestureLabels -contains $hand.gesture.label) "hands[$i].gesture.label invalido"
        Check (Is-InRange01 $hand.gesture.confidence) "hands[$i].gesture.confidence invalido"
    }
}

$documents = @($observations.documents)
for ($i = 0; $i -lt $documents.Count; $i++) {
    $doc = $documents[$i]
    Test-Detection $doc "documents[$i]"
    Check (Has-Prop $doc 'doc_type') "documents[$i].doc_type ausente"
    Check (Has-Prop $doc 'raw_text') "documents[$i].raw_text ausente"
    Check ($doc.contains_pii -eq $true) "documents[$i].contains_pii debe ser true"
    Check ($null -ne $doc.fields) "documents[$i].fields ausente"
    $fields = @($doc.fields)
    for ($j = 0; $j -lt $fields.Count; $j++) {
        $field = $fields[$j]
        Check (Has-Prop $field 'name' -and Has-Prop $field 'value') "documents[$i].fields[$j] nombre/valor ausentes"
        Check (Is-InRange01 $field.confidence) "documents[$i].fields[$j].confidence invalido"
    }
}

# Reglas de consentimiento: el JSON debe reflejar lo que el pipeline ejecuto.
if ($consent.biometrics -eq $false) {
    $faces = @($observations.faces)
    for ($i = 0; $i -lt $faces.Count; $i++) {
        Check (-not (Has-Prop $faces[$i] 'landmarks')) "faces[$i].landmarks presente con biometrics=false"
        Check (-not (Has-Prop $faces[$i] 'expression')) "faces[$i].expression presente con biometrics=false"
    }
}
if ($consent.document_ocr -eq $false) {
    Check (@($observations.documents).Count -eq 0) 'documents no vacio con document_ocr=false'
}

if ($errors.Count -gt 0) {
    Write-Error "INVALIDO: $Path"
    foreach ($err in $errors) { Write-Error "  - $err" }
    exit 1
}

Write-Host "VALIDO: $Path (0 errores)"
