# Smoke test de E1: abre la pagina en Edge headless con camara falsa y comprueba
# que el arnes genera telemetria y JSON valido. Sin dependencias externas.
param(
    [string]$Url = 'http://localhost:8083/index.html',
    [int]$Port = 9333,
    [ValidateSet('efficientdet-lite0', 'ssd-mobilenet-v2')]
    [string]$PersonModel = 'efficientdet-lite0'
)

$modelInfo = if ($PersonModel -eq 'ssd-mobilenet-v2') {
    @{ Label = 'SSD MobileNetV2'; File = 'ssd_mobilenet_v2_float32.tflite'; Source = 'ssd-mobilenet-v2' }
} else {
    @{ Label = 'EfficientDet-Lite0'; File = 'efficientdet_lite0.tflite'; Source = 'efficientdet-lite0' }
}

$edge = @(
    'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    'C:\Program Files\Google\Chrome\Application\chrome.exe'
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $edge) { Write-Error 'No se encontro Edge ni Chrome.'; exit 1 }

$profile = Join-Path $env:TEMP "vision-smoke-$Port"
$args = @(
    '--headless=new',
    '--disable-gpu',
    '--no-first-run',
    '--no-default-browser-check',
    "--user-data-dir=$profile",
    '--remote-debugging-address=127.0.0.1',
    "--remote-debugging-port=$Port",
    '--remote-allow-origins=*',
    '--disable-sync',
    '--disable-features=msEdgeSyncConsent',
    '--use-fake-device-for-media-stream',
    '--use-fake-ui-for-media-stream',
    '--window-size=1280,800',
    'about:blank'
)
$proc = Start-Process -FilePath $edge -ArgumentList $args -PassThru -WindowStyle Hidden
$ws = $null
$failures = [System.Collections.Generic.List[string]]::new()

function Check-Condition([bool]$condition, [string]$message) {
    if ($condition) { Write-Host "  OK  $message" } else { Write-Host "  FAIL $message"; $failures.Add($message) }
}

try {
    $list = $null
    for ($i = 0; $i -lt 30; $i++) {
        try {
            $list = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/json/list" -TimeoutSec 2 -ErrorAction Stop
            if ($list) { break }
        } catch { Start-Sleep -Milliseconds 500 }
    }
    if (-not $list) { throw 'No se pudo conectar con el puerto de depuracion.' }

    $page = $list | Where-Object { $_.type -eq 'page' } | Select-Object -First 1
    if (-not $page) { throw 'No hay pagina disponible en la lista de targets.' }

    # navegar explícitamente porque Edge headless a veces abre la página de sync
    $null = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/json/activate/$($page.id)" -TimeoutSec 2 -ErrorAction SilentlyContinue

    $ws = [System.Net.WebSockets.ClientWebSocket]::new()
    $ct = [System.Threading.CancellationToken]::None
    $wsUrl = $page.webSocketDebuggerUrl -replace 'localhost', '127.0.0.1'
    $ws.ConnectAsync([Uri]$wsUrl, $ct).GetAwaiter().GetResult() | Out-Null

    $script:cdpId = 0
    function Invoke-Cdp([string]$expression) {
        $script:cdpId++
        $payload = @{
            id = $script:cdpId
            method = 'Runtime.evaluate'
            params = @{ expression = $expression; returnByValue = $true; awaitPromise = $false }
        } | ConvertTo-Json -Compress -Depth 8
        $bytes = [Text.Encoding]::UTF8.GetBytes($payload)
        $ws.SendAsync([ArraySegment[byte]]::new($bytes), [System.Net.WebSockets.WebSocketMessageType]::Text, $true, $ct).GetAwaiter().GetResult() | Out-Null

        while ($true) {
            $buffer = New-Object byte[] 65536
            $sb = [System.Text.StringBuilder]::new()
            do {
                $received = $ws.ReceiveAsync([ArraySegment[byte]]::new($buffer), $ct).GetAwaiter().GetResult()
                [void]$sb.Append([Text.Encoding]::UTF8.GetString($buffer, 0, $received.Count))
            } until ($received.EndOfMessage)

            $msg = $sb.ToString() | ConvertFrom-Json
            if ($msg.id -eq $script:cdpId) {
                if ($msg.error) { throw "CDP error: $($msg.error.message)" }
                return $msg.result.result.value
            }
        }
    }

    Write-Host 'E1/E2 smoke test'
    $null = Invoke-Cdp "location.href='$Url'; true"
    Start-Sleep -Seconds 3
    $ready = Invoke-Cdp 'document.body.dataset.ready'
    Check-Condition ($ready -eq 'true') 'app.js se ejecuto (data-ready=true)'

    $null = Invoke-Cdp "(function(){var s=document.getElementById('personModel'); s.value='$PersonModel'; s.dispatchEvent(new Event('change',{bubbles:true})); return true;})()"
    $capText = Invoke-Cdp 'document.getElementById("capabilities").textContent'
    Check-Condition ($capText -like "*$($modelInfo.Label)*") "modelo de personas seleccionado: $($modelInfo.Label)"

    $null = Invoke-Cdp "(function(){var c=document.getElementById('consentCamera'); c.checked=true; c.dispatchEvent(new Event('change',{bubbles:true})); document.getElementById('btnConsent').click(); return true;})()"
    $startEnabled = Invoke-Cdp 'document.getElementById("btnStart").disabled === false'
    Check-Condition $startEnabled 'el boton de camara se habilita tras el consentimiento'

    $null = Invoke-Cdp 'document.getElementById("btnStart").click(); true'
    Start-Sleep -Seconds 4

    $fps = Invoke-Cdp 'document.getElementById("mFps").textContent'
    Check-Condition ($fps -like '*fps*') "FPS observado reportado ($fps)"

    $json = Invoke-Cdp 'document.getElementById("lastJson").textContent'
    Check-Condition ($json -and $json.Length -gt 100) 'se genero un objeto JSON por frame'

    if ($json -and $json.Length -gt 100) {
        $obj = $json | ConvertFrom-Json
        Check-Condition ($obj.schema_version -eq '1.0.0') 'schema_version = 1.0.0'
        Check-Condition ($obj.privacy.frames_leave_browser -eq $false) 'frames_leave_browser = false'
        Check-Condition ($obj.observations.hands.Count -eq 0 -and $obj.observations.documents.Count -eq 0) 'hands/documents vacios (E3/E5 pendientes)'
    Check-Condition ($null -ne $obj.observations.persons -and $null -ne $obj.observations.faces) 'observations.persons/faces presentes'
        Check-Condition ($obj.telemetry.resources.heap_peak_mb -gt 0) 'heap pico medido'
        Check-Condition ($obj.frame.width -eq 1280 -and $obj.frame.height -eq 720) "resolucion 1280x720 ($($obj.frame.width)x$($obj.frame.height))"
    Check-Condition ($obj.telemetry.inference_ms.PSObject.Properties.Name -contains 'persons' -or $obj.telemetry.inference_ms.PSObject.Properties.Name -contains 'faces') 'telemetry.inference_ms incluye personas/caras'
        Check-Condition ($obj.session.consent.camera -eq $true) 'consent.camera registrado en el JSON'
        if (@($obj.observations.persons).Count -gt 0) {
            Check-Condition ($obj.observations.persons[0].source_model -eq $modelInfo.Source) "source_model = $($modelInfo.Source)"
        }
    }

    $resources = Invoke-Cdp 'performance.getEntriesByType("resource").map(function(r){return r.name;})'
    $usesModel = @($resources | Where-Object { $_ -like "*$($modelInfo.File)*" }).Count -gt 0
    Check-Condition $usesModel "modelo local cargado: $($modelInfo.File)"
    $origin = ([Uri]$Url).GetLeftPart([System.UriPartial]::Authority)
    $external = @($resources | Where-Object { $_ -notlike "$origin/*" -and $_ -notlike 'data:*' -and $_ -notlike 'blob:*' })
    Check-Condition ($external.Count -eq 0) "sin peticiones a dominios externos ($(@($resources).Count) recursos locales)"

    $appSource = Get-Content -Raw -Encoding UTF8 (Join-Path $PSScriptRoot '..\app.js')
    Check-Condition ($appSource -notmatch 'fetch\s*\(|XMLHttpRequest|sendBeacon') 'app.js no contiene envios de red'

    $null = Invoke-Cdp 'document.getElementById("btnStop").click(); true'
    $stopped = Invoke-Cdp 'document.getElementById("stageBadge").textContent'
    Check-Condition ($stopped -eq 'detenido') 'la camara se detiene y libera tracks'
} catch {
    Write-Host "  FAIL error del smoke test: $($_.Exception.Message)"
    $failures.Add('error del smoke test')
} finally {
    if ($ws) { try { $ws.CloseAsync([System.Net.WebSockets.WebSocketCloseStatus]::NormalClosure, '', $ct).GetAwaiter().GetResult() | Out-Null } catch {} }
    if ($proc -and -not $proc.HasExited) { Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue }
}

if ($failures.Count) {
    Write-Error "SMOKE E1 FALLO: $($failures.Count) comprobacion(es)"
    exit 1
}
Write-Host 'SMOKE E1/E2 OK'
