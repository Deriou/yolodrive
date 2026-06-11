param(
    [Parameter(Mandatory = $true)]
    [string]$CourseVehicleRoot,

    [switch]$IncludeReIdDataset
)

$ErrorActionPreference = "Stop"

$courseRoot = (Resolve-Path -LiteralPath $CourseVehicleRoot).Path
$moduleRoot = Split-Path -Parent $PSScriptRoot
$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $moduleRoot "..\..")).Path

$courseDataDirectory = Get-ChildItem -LiteralPath $courseRoot -Directory |
    Where-Object { $_.Name -like "1.*" } |
    Select-Object -First 1
$courseSourceDirectory = Get-ChildItem -LiteralPath $courseRoot -Directory |
    Where-Object { $_.Name -like "2.*" } |
    Select-Object -First 1

if ($null -eq $courseDataDirectory) {
    throw "A dataset directory starting with '1.' was not found under $courseRoot"
}
if ($null -eq $courseSourceDirectory) {
    throw "A source directory starting with '2.' was not found under $courseRoot"
}

$courseData = $courseDataDirectory.FullName
$courseCodeDirectory = Get-ChildItem -LiteralPath $courseSourceDirectory.FullName `
    -Directory -Recurse -Filter "deepsort_traffic" |
    Select-Object -First 1

if ($null -eq $courseCodeDirectory) {
    throw "The deepsort_traffic source directory was not found."
}
$courseCode = $courseCodeDirectory.FullName

$targetData = Join-Path $repositoryRoot "data\vehicle"
$targetWeights = Join-Path $repositoryRoot "weights\vehicle"
$targetReIdWeights = Join-Path $targetWeights "deepsort"

New-Item -ItemType Directory -Path $targetData -Force | Out-Null
New-Item -ItemType Directory -Path $targetWeights -Force | Out-Null
New-Item -ItemType Directory -Path $targetReIdWeights -Force | Out-Null

foreach ($folderName in @("images", "labels", "videos")) {
    $source = Join-Path $courseData $folderName
    if (Test-Path -LiteralPath $source -PathType Container) {
        Write-Host "Copying $folderName..."
        Copy-Item -LiteralPath $source -Destination $targetData -Recurse -Force
    }
}

if ($IncludeReIdDataset) {
    $reIdSource = Join-Path $courseData "car-reid-dataset"
    if (Test-Path -LiteralPath $reIdSource -PathType Container) {
        Write-Host "Copying optional ReID dataset..."
        Copy-Item -LiteralPath $reIdSource -Destination $targetData -Recurse -Force
    }
}

$detectorWeightSource = Join-Path $courseCode "weights"
foreach ($weightName in @("highway_m_300.pt", "highway_n_300.pt", "highway_s_300.pt")) {
    $source = Join-Path $detectorWeightSource $weightName
    if (Test-Path -LiteralPath $source -PathType Leaf) {
        Copy-Item -LiteralPath $source -Destination $targetWeights -Force
    }
}

$reIdWeightSource = Join-Path $courseCode "deep_sort\deep_sort\deep\checkpoint\ckpt.t7"
if (-not (Test-Path -LiteralPath $reIdWeightSource -PathType Leaf)) {
    throw "DeepSORT ReID weight not found: $reIdWeightSource"
}
Copy-Item -LiteralPath $reIdWeightSource -Destination $targetReIdWeights -Force

Write-Host ""
Write-Host "Course assets are ready."
Write-Host "Data:    $targetData"
Write-Host "Weights: $targetWeights"
Write-Host "Check:   python scripts/check_assets.py"
