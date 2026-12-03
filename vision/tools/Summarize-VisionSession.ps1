# Resume una sesión exportada (.ndjson) de vision/index.html.
# Uso: powershell -ExecutionPolicy Bypass -File vision\tools\Summarize-VisionSession.ps1 -Path .\vision-e2-run1.ndjson
param(
    [Parameter(Mandatory = $true)][string]$Path
)

function Get-Percentile([double[]]$values, [double]$p) {
    if (-not $values -or $values.Count -eq 0) { return 0 }
    $sorted = $values | Sort-Object
    $idx = ($sorted.Count - 1) * $p
    $lo = [math]::Floor($idx)
    $hi = [math]::Ceiling($idx)
    if ($lo -eq $hi) { return [double]$sorted[$lo] }
    return [double]$sorted[$lo] + ([double]$sorted[$hi] - [double]$sorted[$lo]) * ($idx - $lo)
}

if (-not (Test-Path -LiteralPath $Path)) {
    Write-Error "No se encontro: $Path"
    exit 1
}

$lines = Get-Content -Encoding UTF8 -LiteralPath $Path | Where-Object { $_.Trim().Length -gt 0 }
if ($lines.Count -eq 0) { Write-Error "Archivo vacio: $Path"; exit 1 }
$frames = $lines | ForEach-Object { $_ | ConvertFrom-Json }
$last = $frames[$frames.Count - 1]

$e2e = @($frames | ForEach-Object { [double]$_.telemetry.e2e_ms })
$durMs = [double]$last.frame.timestamp_ms - [double]$frames[0].frame.timestamp_ms
$durS = [math]::Round($durMs / 1000, 1)

$summary = [ordered]@{
    archivo = (Split-Path -Leaf $Path)
    frames = $frames.Count
    duracion_s = $durS
    fps_observado = $last.telemetry.fps
    intervalo_p50_ms = $last.telemetry.frame_interval_ms.p50
    intervalo_p95_ms = $last.telemetry.frame_interval_ms.p95
    frames_caidos = $last.telemetry.dropped_frames
    e2e_p50_ms = [math]::Round((Get-Percentile $e2e 0.5), 2)
    e2e_p95_ms = [math]::Round((Get-Percentile $e2e 0.95), 2)
    heap_pico_mb = $last.telemetry.resources.heap_peak_mb
    backend = $last.telemetry.resources.backend
    device_memory_gb = $last.telemetry.resources.device_memory_gb
    hardware_concurrency = $last.telemetry.resources.hardware_concurrency
    resolucion = "$($last.frame.width)x$($last.frame.height)"
}

foreach ($stage in @('persons', 'faces')) {
    $inf = $last.telemetry.inference_ms.$stage
    if ($null -ne $inf) {
        $summary["${stage}_p50_ms"] = $inf.p50
        $summary["${stage}_p95_ms"] = $inf.p95
    }
}

$summary['personas_ultimo_frame'] = @($last.observations.persons).Count
$summary['caras_ultimo_frame'] = @($last.observations.faces).Count
$summary['frames_leave_browser'] = $last.privacy.frames_leave_browser

Write-Host "== Resumen =="
[PSCustomObject]$summary | Format-List

Write-Host "== Fila Markdown =="
$cols = @('archivo','fps_observado','intervalo_p50_ms','intervalo_p95_ms','frames_caidos','e2e_p50_ms','e2e_p95_ms','persons_p50_ms','persons_p95_ms','faces_p50_ms','faces_p95_ms','heap_pico_mb','backend')
$vals = $cols | ForEach-Object { if ($summary.Contains($_)) { $summary[$_] } else { '' } }
Write-Host ("| " + ($cols -join " | ") + " |")
Write-Host ("| " + (($cols | ForEach-Object { '---' }) -join " | ") + " |")
Write-Host ("| " + ($vals -join " | ") + " |")
