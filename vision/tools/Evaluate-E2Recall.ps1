# Calcula recall@IoU y precision sobre el set etiquetado de E2.
# Uso:
#   powershell -ExecutionPolicy Bypass -File .\vision\tools\Evaluate-E2Recall.ps1 `
#     -Annotations .\vision\labels\e2_set\annotations.ndjson `
#     -Predictions .\vision-e2-recall-ssd-mobilenet-v2.ndjson,.\vision-e2-recall-efficientdet-lite0.ndjson
param(
    [Parameter(Mandatory = $true)]
    [string]$Annotations,
    [Parameter(Mandatory = $true)]
    [string[]]$Predictions,
    [double]$IoU = 0.5,
    [double]$ScoreThreshold = 0.0,
    [string]$Out = 'vision\docs\E2_RECALL.md'
)
$ErrorActionPreference = 'Stop'

function Get-Box($Raw, [double]$Width, [double]$Height) {
    if ($null -eq $Raw) { return $null }
    $names = @($Raw.PSObject.Properties.Name)
    if ($names -contains 'xmin') {
        $xmin = [double]$Raw.xmin
        $ymin = [double]$Raw.ymin
        $xmax = [double]$Raw.xmax
        $ymax = [double]$Raw.ymax
    } elseif ($names -contains 'x') {
        $xmin = [double]$Raw.x
        $ymin = [double]$Raw.y
        $xmax = [double]$Raw.x + [double]$Raw.w
        $ymax = [double]$Raw.y + [double]$Raw.h
    } else {
        return $null
    }
    return @{
        xmin = [math]::Max(0, $xmin)
        ymin = [math]::Max(0, $ymin)
        xmax = [math]::Min($Width, $xmax)
        ymax = [math]::Min($Height, $ymax)
    }
}

function Get-IoU($A, $B) {
    $ixmin = [math]::Max([double]$A.xmin, [double]$B.xmin)
    $iymin = [math]::Max([double]$A.ymin, [double]$B.ymin)
    $ixmax = [math]::Min([double]$A.xmax, [double]$B.xmax)
    $iymax = [math]::Min([double]$A.ymax, [double]$B.ymax)
    $iw = [math]::Max(0, $ixmax - $ixmin)
    $ih = [math]::Max(0, $iymax - $iymin)
    $inter = $iw * $ih
    if ($inter -le 0) { return 0.0 }
    $areaA = [math]::Max(0, [double]$A.xmax - [double]$A.xmin) * [math]::Max(0, [double]$A.ymax - [double]$A.ymin)
    $areaB = [math]::Max(0, [double]$B.xmax - [double]$B.xmin) * [math]::Max(0, [double]$B.ymax - [double]$B.ymin)
    $union = $areaA + $areaB - $inter
    if ($union -le 0) { return 0.0 }
    return $inter / $union
}

function Get-MatchStats($Gt, $Pred) {
    $gt = @($Gt)
    $pred = @($Pred)
    $pairs = @()
    for ($i = 0; $i -lt $gt.Count; $i += 1) {
        for ($j = 0; $j -lt $pred.Count; $j += 1) {
            if ($gt[$i].image_id -ne $pred[$j].image_id) { continue }
            $score = Get-IoU $gt[$i].box $pred[$j].box
            if ($score -ge $IoU) { $pairs += @{ i = $i; j = $j; score = $score } }
        }
    }
    $pairs = @($pairs | Sort-Object -Property score -Descending)
    $usedGt = @{}
    $usedPred = @{}
    foreach ($pair in $pairs) {
        if ($usedGt.ContainsKey($pair.i) -or $usedPred.ContainsKey($pair.j)) { continue }
        $usedGt[$pair.i] = $true
        $usedPred[$pair.j] = $true
    }
    $tp = $usedGt.Count
    $fp = $pred.Count - $tp
    $fn = $gt.Count - $tp
    $recall = if ($gt.Count -gt 0) { $tp / $gt.Count } else { 0.0 }
    $precision = if (($tp + $fp) -gt 0) { $tp / ($tp + $fp) } else { 0.0 }
    return @{
        gt = $gt.Count
        tp = $tp
        fp = $fp
        fn = $fn
        recall = $recall
        precision = $precision
    }
}

function Get-Verdict([double]$Recall) {
    if ($Recall -ge 0.70) { return 'confirmado' }
    if ($Recall -ge 0.50) { return 'viable con ajustes' }
    return 'no viable'
}

function Format-Pct([double]$Value) {
    return "$( [math]::Round($Value * 100, 1) ) %"
}

$annPath = [string]$Annotations
$annLines = @(Get-Content -LiteralPath $annPath -Encoding UTF8 | Where-Object { $_.Trim().Length -gt 0 })
$annItems = @()
foreach ($line in $annLines) {
    $annItems += ,($line | ConvertFrom-Json)
}
$annByImage = @{}
foreach ($a in $annItems) {
    $annByImage[[string]$a.image_id] = $a
}
$results = @()
foreach ($predFile in $Predictions) {
    $predPath = [string]$predFile
    $predRows = @()
    foreach ($line in @(Get-Content -LiteralPath $predPath -Encoding UTF8 | Where-Object { $_.Trim().Length -gt 0 })) {
        $predRows += ,($line | ConvertFrom-Json)
    }
    $predByImage = @{}
    foreach ($p in $predRows) { $predByImage[[string]$p.image_id] = $p }

    $gtPersons = @()
    $gtFaces = @()
    $predPersons = @()
    $predFaces = @()

    foreach ($entry in $annByImage.GetEnumerator()) {
        $imageId = [string]$entry.Key
        $ann = $entry.Value
        $w = [double]$ann.width
        $h = [double]$ann.height

        foreach ($b in @($ann.persons)) {
            $box = Get-Box $b $w $h
            if ($null -ne $box) { $gtPersons += @{ image_id = $imageId; box = $box } }
        }
        foreach ($b in @($ann.faces)) {
            $box = Get-Box $b $w $h
            if ($null -ne $box) { $gtFaces += @{ image_id = $imageId; box = $box } }
        }

        if ($predByImage.ContainsKey($imageId)) {
            $p = $predByImage[$imageId]
            foreach ($d in @($p.persons)) {
                if ([double]$d.confidence -lt $ScoreThreshold) { continue }
                $box = Get-Box $d.bbox $w $h
                if ($null -ne $box) { $predPersons += @{ image_id = $imageId; box = $box } }
            }
            foreach ($d in @($p.faces)) {
                if ([double]$d.confidence -lt $ScoreThreshold) { continue }
                $box = Get-Box $d.bbox $w $h
                if ($null -ne $box) { $predFaces += @{ image_id = $imageId; box = $box } }
            }
        }
    }

    $ps = Get-MatchStats $gtPersons $predPersons
    $fs = Get-MatchStats $gtFaces $predFaces
    $totGt = [int]$ps.gt + [int]$fs.gt
    $totTp = [int]$ps.tp + [int]$fs.tp
    $totFp = [int]$ps.fp + [int]$fs.fp
    $totFn = [int]$ps.fn + [int]$fs.fn
    $microRecall = if ($totGt -gt 0) { $totTp / $totGt } else { 0.0 }
    $microPrecision = if (($totTp + $totFp) -gt 0) { $totTp / ($totTp + $totFp) } else { 0.0 }

    $results += @{
        file = [IO.Path]::GetFileName($predFile)
        model = if ($predRows.Count -gt 0) { [string]$predRows[0].source_model } else { 'unknown' }
        persons = $ps
        faces = $fs
        overall = @{
            gt = $totGt
            tp = $totTp
            fp = $totFp
            fn = $totFn
            recall = $microRecall
            precision = $microPrecision
        }
    }
}

$lines = @()
$lines += '# E2 - Recall@0,5 sobre set etiquetado'
$lines += ''
$lines += "Fecha: $(Get-Date -Format 'yyyy-MM-dd'). IoU >= $IoU. Score >= $ScoreThreshold. Umbrales: >= 0,70 confirmado | 0,50-0,69 viable con ajustes | < 0,50 no viable."
$lines += ''
$lines += '| Predicciones | Modelo | Clase | GT | TP | FP | FN | Recall | Precision | Veredicto |'
$lines += '|---|---|---|---:|---:|---:|---:|---:|---:|---|'
foreach ($r in $results) {
    foreach ($item in @(
        @{ name = 'Personas'; stats = $r.persons },
        @{ name = 'Caras'; stats = $r.faces },
        @{ name = 'Overall'; stats = $r.overall }
    )) {
        $s = $item.stats
        $lines += "| $($r.file) | $($r.model) | $($item.name) | $($s.gt) | $($s.tp) | $($s.fp) | $($s.fn) | $(Format-Pct $s.recall) | $(Format-Pct $s.precision) | $(Get-Verdict $s.recall) |"
    }
}
$lines += ''
$lines += 'Nota: TP = coincidencia con IoU >= umbral; GT = cajas etiquetadas; FP/FN = falsos positivos/negativos. El veredicto final de E2 se toma con el recall de personas y caras por separado, no solo con el overall.'

$dir = Split-Path -Parent $Out
if ($dir -and -not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
Set-Content -LiteralPath $Out -Value ($lines -join "`n") -Encoding UTF8

foreach ($r in $results) {
    Write-Output ("RESULT model={0} persons_recall={1} faces_recall={2} overall_recall={3} file={4}" -f `
        $r.model, (Format-Pct $r.persons.recall), (Format-Pct $r.faces.recall), (Format-Pct $r.overall.recall), $r.file)
}
Write-Output "REPORT_OK: $Out"
