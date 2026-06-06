$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

Write-Host "Starting services with docker compose..."
docker compose up --build -d

Write-Host ""
Write-Host "API:    http://localhost:5000/health"
Write-Host "Nginx:  http://localhost:8080/health"
Write-Host ""
Write-Host "Test predict:"
Write-Host '  curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d @configs/sample_request.json'
