$ruta = (Get-Location).Path
$pathActual = [Environment]::GetEnvironmentVariable("Path", "User")
if ($pathActual -notlike "*$ruta*") {
    [Environment]::SetEnvironmentVariable("Path", "$pathActual;$ruta", "User")
    Write-Host "Listo! Carpeta agregada al PATH."
}
