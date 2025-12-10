param()

# Create a venv, install requirements, and run the Flask app
$venvPath = Join-Path $PSScriptRoot 'venv'
if (-not (Test-Path $venvPath)) {
    python -m venv $venvPath
}

& "$venvPath\Scripts\pip.exe" install -r "$PSScriptRoot\requirements.txt"

Write-Host "Starting Flask app (port 3000)"
& "$venvPath\Scripts\python.exe" "$PSScriptRoot\app.py"
