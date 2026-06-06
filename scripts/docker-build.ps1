$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

$ImageName = if ($env:DOCKER_IMAGE) { $env:DOCKER_IMAGE } else { "credit-default-api:latest" }

Write-Host "Checking trained models..."
$requiredModels = @(
    "models\model_v1.joblib",
    "models\model_v2.joblib",
    "models\model_metadata.json"
)

foreach ($file in $requiredModels) {
    if (-not (Test-Path $file)) {
        Write-Host "Models not found. Training..."
        $env:PYTHONPATH = "."
        if (Test-Path ".\venv\Scripts\python.exe") {
            .\venv\Scripts\python.exe -m src.credit_default.train
        } else {
            python -m src.credit_default.train
        }
        break
    }
}

Write-Host "Building Docker image: $ImageName"
docker build -t $ImageName .

Write-Host "Done. Run with:"
Write-Host "  docker run -p 5000:5000 $ImageName"
Write-Host "  docker compose up"
