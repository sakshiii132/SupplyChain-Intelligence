[CmdletBinding()]
param(
    [switch]$SkipTests,
    [switch]$SkipRuff,
    [switch]$SkipModelLoad
)

$ErrorActionPreference = "Continue"
$ProjectRoot = (Get-Location).Path

function Write-Section([string]$Title) {
    Write-Host ""
    Write-Host ("=" * 72) -ForegroundColor DarkGray
    Write-Host " $Title" -ForegroundColor Cyan
    Write-Host ("=" * 72) -ForegroundColor DarkGray
}

$script:Results = [System.Collections.Generic.List[object]]::new()

function Add-Result([string]$Area, [string]$Check, [string]$Status, [string]$Details = "") {
    $script:Results.Add([PSCustomObject]@{
        Area = $Area
        Check = $Check
        Status = $Status
        Details = $Details
    })
    $color = switch ($Status) {
        "PASS" { "Green" }
        "FAIL" { "Red" }
        "PENDING" { "Yellow" }
        default { "Gray" }
    }
    Write-Host ("[{0}] {1}: {2}" -f $Status, $Check, $Details) -ForegroundColor $color
}

function Test-PathCheck([string]$Area, [string]$RelativePath, [string]$Description) {
    $fullPath = Join-Path $ProjectRoot $RelativePath
    if (Test-Path $fullPath) {
        Add-Result $Area $Description "PASS" $RelativePath
    }
    else {
        Add-Result $Area $Description "FAIL" "Missing: $RelativePath"
    }
}

function Invoke-ProjectCommand(
    [string]$Area,
    [string]$Description,
    [string]$Executable,
    [string[]]$Arguments
) {
    Write-Host "`nRunning: $Executable $($Arguments -join ' ')" -ForegroundColor DarkCyan
    & $Executable @Arguments
    $exitCode = $LASTEXITCODE
    if ($exitCode -eq 0) {
        Add-Result $Area $Description "PASS" "Command completed successfully."
    }
    else {
        Add-Result $Area $Description "FAIL" "Command exited with code $exitCode."
    }
}

Write-Host "SUPPLYCHAIN INTELLIGENCE - PROJECT READINESS AUDIT" -ForegroundColor White
Write-Host "Project: $ProjectRoot"
Write-Host "Started: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"

if (-not (Test-Path (Join-Path $ProjectRoot "backend\app\main.py"))) {
    Write-Host "ERROR: Run this script from the SupplyChain-Intelligence project root." -ForegroundColor Red
    exit 2
}

Write-Section "BACKEND STRUCTURE"
$backendChecks = @(
    @{ Path = "backend\app\main.py"; Name = "FastAPI application entry point" },
    @{ Path = "backend\app\core\config.py"; Name = "Application configuration" },
    @{ Path = "backend\app\core\database.py"; Name = "Database configuration" },
    @{ Path = "backend\app\api\v1\endpoints\auth.py"; Name = "Authentication endpoints" },
    @{ Path = "backend\app\api\v1\endpoints\suppliers.py"; Name = "Supplier endpoints" },
    @{ Path = "backend\app\api\v1\endpoints\supplier_deliveries.py"; Name = "Supplier delivery endpoints" },
    @{ Path = "backend\app\api\v1\endpoints\inventory.py"; Name = "Inventory endpoints" },
    @{ Path = "backend\app\services\supplier_risk_service.py"; Name = "Rule-based supplier risk service" },
    @{ Path = "backend\app\services\supplier_delivery_service.py"; Name = "Supplier performance service" }
)
foreach ($item in $backendChecks) {
    Test-PathCheck "Backend" $item.Path $item.Name
}

Write-Section "DATABASE AND MIGRATIONS"
Test-PathCheck "Database" "alembic.ini" "Alembic configuration"
Test-PathCheck "Database" "backend\alembic" "Migration directory"
Test-PathCheck "Database" "backend\tests\conftest.py" "Test database isolation setup"

if (Get-Command alembic -ErrorAction SilentlyContinue) {
    Invoke-ProjectCommand "Database" "Alembic migration heads" "alembic" @("heads")
}
else {
