param(
    [Parameter(Mandatory = $true)]
    [string]$DockerHubUser,

    [string]$Tag = "latest"
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

$LocalImage = "credit-default-api:$Tag"
$RemoteImage = "${DockerHubUser}/credit-default-api:$Tag"

& "$ProjectRoot\scripts\docker-build.ps1"

Write-Host "Tagging $LocalImage -> $RemoteImage"
docker tag $LocalImage $RemoteImage

Write-Host "Pushing to Docker Hub..."
docker push $RemoteImage

Write-Host "Published: $RemoteImage"
