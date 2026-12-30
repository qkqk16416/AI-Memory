# Nightly sync: commit and push memory vault changes to GitHub.
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot

$LogDir = Join-Path $Root "tools"
$LogFile = Join-Path $LogDir ".sync_github.log"

function Write-Log {
    param([string]$Message)
    $line = "{0} {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $Message
    Add-Content -Path $LogFile -Value $line -Encoding UTF8
}

try {
    Set-Location $Root
    Write-Log "sync start"

    $porcelain = git status --porcelain 2>&1
    if (-not $porcelain) {
        Write-Log "no changes, skip"
        exit 0
    }

    git add -A
    $date = Get-Date -Format "yyyy-MM-dd"
    git commit -m "chore: nightly memory vault sync $date"
    if ($LASTEXITCODE -ne 0) {
        Write-Log "commit failed exit=$LASTEXITCODE"
        exit $LASTEXITCODE
    }

    git push origin HEAD
    if ($LASTEXITCODE -ne 0) {
        Write-Log "push failed exit=$LASTEXITCODE"
        exit $LASTEXITCODE
    }

    Write-Log "sync ok"
    exit 0
}
catch {
    Write-Log ("error: " + $_.Exception.Message)
    exit 1
}