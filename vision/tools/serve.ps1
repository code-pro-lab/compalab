# Servidor estático mínimo para la carpeta vision/. Sin dependencias externas.
# Uso: powershell -ExecutionPolicy Bypass -File vision\tools\serve.ps1 [-Port 8082]
param([int]$Port = 8082)

$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path.TrimEnd('\')
$mime = @{
  '.html'   = 'text/html; charset=utf-8'
  '.js'     = 'text/javascript; charset=utf-8'
  '.mjs'    = 'text/javascript; charset=utf-8'
  '.css'    = 'text/css; charset=utf-8'
  '.json'   = 'application/json; charset=utf-8'
  '.wasm'   = 'application/wasm'
  '.tflite' = 'application/octet-stream'
  '.ps1'    = 'text/plain; charset=utf-8'
  '.md'     = 'text/plain; charset=utf-8'
}

$listener = [System.Net.HttpListener]::new()
$listener.Prefixes.Add("http://localhost:$Port/")
$listener.Start()
Write-Host "Sirviendo $root en http://localhost:$Port/ (Ctrl+C para detener)"

try {
  while ($listener.IsListening) {
    $context = $listener.GetContext()
    try {
      $path = [Uri]::UnescapeDataString($context.Request.Url.AbsolutePath).TrimStart('/')
      if ([string]::IsNullOrWhiteSpace($path)) { $path = 'index.html' }
      $full = [IO.Path]::GetFullPath([IO.Path]::Combine($root, $path))
      $insideRoot = $full.StartsWith($root + '\', [StringComparison]::OrdinalIgnoreCase)

      if (-not $insideRoot) {
        $context.Response.StatusCode = 403
      } elseif (-not (Test-Path -LiteralPath $full -PathType Leaf)) {
        $context.Response.StatusCode = 404
      } else {
        $ext = [IO.Path]::GetExtension($full).ToLowerInvariant()
        $context.Response.ContentType = if ($mime.ContainsKey($ext)) { $mime[$ext] } else { 'application/octet-stream' }
        $bytes = [IO.File]::ReadAllBytes($full)
        $context.Response.ContentLength64 = $bytes.Length
        $context.Response.OutputStream.Write($bytes, 0, $bytes.Length)
      }
    } catch {
      $context.Response.StatusCode = 500
      Write-Warning $_.Exception.Message
    } finally {
      $context.Response.Close()
    }
  }
} finally {
  $listener.Stop()
  $listener.Close()
}
