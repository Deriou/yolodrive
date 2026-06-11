param(
    [string]$EnvironmentName = "yolodrive-vehicle"
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command conda -ErrorAction SilentlyContinue)) {
    throw "Conda was not found."
}

$environmentInfo = conda env list --json | ConvertFrom-Json
$environmentPath = $environmentInfo.envs |
    Where-Object { (Split-Path -Leaf $_) -eq $EnvironmentName } |
    Select-Object -First 1
if (-not $environmentPath) {
    throw "Conda environment was not found: $EnvironmentName"
}

$intelPackage = conda list --name $EnvironmentName intel-openmp --json |
    ConvertFrom-Json |
    Select-Object -First 1
if (-not $intelPackage) {
    throw "intel-openmp is not installed in $EnvironmentName."
}

$condaInfo = conda info --json | ConvertFrom-Json
$packageFolderName = "intel-openmp-$($intelPackage.version)-$($intelPackage.build_string)"
$intelDll = $null
foreach ($packageDirectory in $condaInfo.pkgs_dirs) {
    $candidate = Join-Path $packageDirectory `
        "$packageFolderName\Library\bin\libiomp5md.dll"
    if (Test-Path $candidate) {
        $intelDll = $candidate
        break
    }
}
if (-not $intelDll) {
    throw "The cached Intel OpenMP DLL was not found."
}

$targetDll = Join-Path $environmentPath "Library\bin\libiomp5md.dll"
Write-Host "Restoring Intel OpenMP DLL required by PyTorch..."
Copy-Item -LiteralPath $intelDll -Destination $targetDll -Force

Write-Host "Restoring project NumPy and Pillow versions..."
conda run --name $EnvironmentName python -m pip install `
    --force-reinstall --no-deps "numpy==1.23.5" "Pillow==9.5.0"
if ($LASTEXITCODE -ne 0) {
    throw "NumPy/Pillow repair failed."
}

Write-Host "Verifying PyTorch..."
conda run --name $EnvironmentName python -c `
    "import numpy; import PIL; import torch; print('numpy:', numpy.__version__); print('Pillow:', PIL.__version__); print('torch:', torch.__version__); print('CUDA available:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
if ($LASTEXITCODE -ne 0) {
    throw "PyTorch verification failed."
}

Write-Host "PyTorch runtime repair completed."
