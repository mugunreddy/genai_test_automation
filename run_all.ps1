# Run-all script: sets up venv, installs deps, runs app, executes Behave tests, generates report and agent prompt
# Usage: PowerShell -ExecutionPolicy Bypass -File .\run_all.ps1

Set-StrictMode -Version Latest

$ErrorActionPreference = 'Stop'
$root = Split-Path -Path $MyInvocation.MyCommand.Definition -Parent
Push-Location $root

# locate python
$pythonCmd = $null
try {
    $pythonCmd = (Get-Command python -ErrorAction SilentlyContinue).Source
} catch {}
if (-not $pythonCmd) {
    Write-Error "Python not found on PATH. Install Python 3 and retry."
    Exit 1
}
Write-Host "Using Python: $pythonCmd"

# create venv if missing
$venvPath = Join-Path $root ".venv"
$venvPython = Join-Path $venvPath "Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "Creating virtual environment..."
    & $pythonCmd -m venv $venvPath
}

# upgrade pip and install requirements
Write-Host "Installing dependencies into virtualenv..."
& $venvPython -m pip install --upgrade pip
if (Test-Path (Join-Path $root "requirements-app.txt")) {
    & $venvPython -m pip install -r requirements-app.txt
}
if (Test-Path (Join-Path $root "requirements.txt")) {
    & $venvPython -m pip install -r requirements.txt
}

# start the Flask app
Write-Host "Starting Flask app..."
$startInfo = New-Object System.Diagnostics.ProcessStartInfo
$startInfo.FileName = $venvPython
$startInfo.Arguments = "app/app.py"
$startInfo.RedirectStandardOutput = $true
$startInfo.RedirectStandardError = $true
$startInfo.UseShellExecute = $false
$proc = [System.Diagnostics.Process]::Start($startInfo)

# wait for readiness
$ready = $false
$timeout = 30
$start = Get-Date
while (-not $ready -and (Get-Date).Subtract($start).TotalSeconds -lt $timeout) {
    try {
        $resp = Invoke-WebRequest -Uri http://127.0.0.1:5000/login -UseBasicParsing -TimeoutSec 1
        if ($resp.StatusCode -eq 200) { $ready = $true; break }
    } catch {
        Start-Sleep -Milliseconds 500
    }
}
if (-not $ready) {
    Write-Host "App did not start within $timeout seconds. Dumping stdout/stderr..."
    $proc.StandardOutput.ReadToEnd() | Write-Host
    $proc.StandardError.ReadToEnd() | Write-Host
    $proc.Kill()
    Exit 1
}
Write-Host "App started. Running Behave tests..."

# run behave
& $venvPython -m behave --format json.pretty --outfile report.json

Write-Host "Generating agent prompt..."
& $venvPython agent_stub.py > agent_prompt.txt

Write-Host "Stopping app..."
try {
    if (-not $proc.HasExited) { $proc.Kill(); $proc.WaitForExit(5000) }
} catch {
    Write-Warning "Failed to stop process cleanly: $_"
}

Pop-Location
Write-Host "Done. report.json and agent_prompt.txt created in $root"
Exit 0
