$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
function Invoke-Checked {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed (exit $LASTEXITCODE)." }
}
try {
    $branch = git branch --show-current
    if ($LASTEXITCODE -ne 0 -or $branch -ne 'main') { throw 'Switch to the main branch first.' }
    $staged = @(git diff --cached --name-only)
    if ($LASTEXITCODE -ne 0) { throw 'Cannot inspect staged files.' }
    if ($staged.Count -gt 0) { throw 'Existing staged changes detected. Review or unstage them first.' }
    Invoke-Checked -Program git -Arguments @('fetch','origin','main')
    $behind = git rev-list --count HEAD..origin/main
    if ($LASTEXITCODE -ne 0 -or $behind -ne '0') { throw 'Local branch is behind GitHub. Synchronize before publishing.' }
    Invoke-Checked -Program python -Arguments @('-m','py_compile','app.py')
    $allowed = @('app.py','geo_component/index.html','matrix_component/index.html','publish.ps1')
    $files = @($allowed | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf })
    Invoke-Checked -Program git -Arguments (@('add','--') + $files)
    git diff --cached --quiet
    if ($LASTEXITCODE -eq 0) { Write-Host 'No new changes to commit.' }
    elseif ($LASTEXITCODE -eq 1) {
        Invoke-Checked -Program git -Arguments @('diff','--cached','--stat')
        $message = Read-Host 'Commit description (blank cancels)'
        if ([string]::IsNullOrWhiteSpace($message)) {
            Invoke-Checked -Program git -Arguments (@('restore','--staged','--') + $files)
            Write-Host 'Cancelled.'
            return
        }
        Invoke-Checked -Program git -Arguments @('commit','-m',$message)
    } else { throw 'Cannot inspect staged changes.' }
    Invoke-Checked -Program git -Arguments @('push','origin','main')
    Write-Host 'GitHub push succeeded. Check Streamlit Cloud for deployment status.'
} catch {
    Write-Error $_
    exit 1
}
