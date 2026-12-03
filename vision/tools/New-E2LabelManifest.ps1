# Genera vision/labels/e2_set/manifest.json a partir de las imágenes del set etiquetado.
param(
    [string]$ImagesDir = 'vision\labels\e2_set\images',
    [string]$Out = 'vision\labels\e2_set\manifest.json'
)
$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $ImagesDir)) {
    throw "No existe la carpeta de imágenes: $ImagesDir"
}
$files = @(
    Get-ChildItem -LiteralPath $ImagesDir -File |
        Where-Object { $_.Extension -in @('.jpg', '.jpeg', '.png') } |
        Sort-Object Name |
        ForEach-Object { $_.Name }
)
$json = if ($files.Count -eq 0) { '[]' } else { ($files | ConvertTo-Json -Depth 2) }
Set-Content -LiteralPath $Out -Value $json -Encoding UTF8
Write-Output "MANIFEST_OK images=$($files.Count) out=$Out"
