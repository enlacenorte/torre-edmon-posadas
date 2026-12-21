# Auto commit + push del visor (visor_maestro_edmon) cuando hay cambios. Vercel despliega solo al recibir el push a main.
# Uso: powershell -File tools\autopush_visor.ps1   (queda corriendo; Ctrl+C para detener)
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path
$carpeta = "visor_maestro_edmon"
Set-Location $repo
$espera = 25   # segundos sin cambios antes de commitear (agrupa ediciones seguidas)
Write-Host "Auto-push activo en $repo/$carpeta (espera $espera s tras el ultimo cambio)"
while ($true) {
  Start-Sleep -Seconds 10
  $estado = git status --porcelain -- $carpeta ":(exclude)$carpeta/capturas_qa" 2>$null
  if (-not $estado) { continue }
  $h1 = ($estado | Out-String).GetHashCode(); Start-Sleep -Seconds $espera
  $estado2 = git status --porcelain -- $carpeta ":(exclude)$carpeta/capturas_qa" 2>$null
  if (($estado2 | Out-String).GetHashCode() -ne $h1) { continue }   # sigue cambiando: esperar
  git add -A -- $carpeta ":(exclude)$carpeta/capturas_qa" 2>$null
  $n = (git diff --cached --name-only | Measure-Object).Count
  if ($n -eq 0) { continue }
  git commit -q -m "visor: auto-commit $(Get-Date -Format 'yyyy-MM-dd HH:mm') ($n archivos)" 2>$null
  git pull --rebase -q origin main 2>$null
  git push -q origin main 2>&1 | Out-Null
  Write-Host "$(Get-Date -Format HH:mm:ss) push de $n archivos"
}
