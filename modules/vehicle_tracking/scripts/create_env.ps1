param(
    [switch]$Cpu
)

$ErrorActionPreference = "Stop"

$moduleRoot = Split-Path -Parent $PSScriptRoot
$environmentFile = if ($Cpu) {
    Join-Path $moduleRoot "environment-cpu.yml"
} else {
    Join-Path $moduleRoot "environment.yml"
}
$environmentName = if ($Cpu) {
    "yolodrive-vehicle-cpu"
} else {
    "yolodrive-vehicle"
}

if (-not (Get-Command conda -ErrorAction SilentlyContinue)) {
    throw "Conda was not found. Install Miniconda or Anaconda and reopen PowerShell."
}

$environmentInfo = conda env list --json | ConvertFrom-Json
$environmentExists = $false

foreach ($environmentPath in $environmentInfo.envs) {
    if ((Split-Path -Leaf $environmentPath) -eq $environmentName) {
        $environmentExists = $true
        break
    }
}

Push-Location $moduleRoot
try {
    if ($environmentExists) {
        Write-Host "Updating Conda environment: $environmentName"
        conda env update --name $environmentName --file $environmentFile --prune --solver libmamba
    } else {
        Write-Host "Creating Conda environment: $environmentName"
        conda env create --file $environmentFile --solver libmamba
    }

    if ($LASTEXITCODE -ne 0) {
        throw "Conda failed with exit code $LASTEXITCODE."
    }

    Write-Host ""
    Write-Host "Environment is ready."
    Write-Host "Activate: conda activate $environmentName"
    Write-Host "Verify:   python scripts/verify_environment.py"
} finally {
    Pop-Location
}
