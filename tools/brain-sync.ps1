[CmdletBinding()]
param(
    [string]$BrainHome = $env:AI_BRAIN_HOME
)

if (-not $BrainHome) { $BrainHome = 'C:\Users\Administrator\ai-super-brain' }
if (-not (Test-Path (Join-Path $BrainHome '.git'))) { throw "Not a Git repository: $BrainHome" }

$mutex = New-Object System.Threading.Mutex($false, 'Global\AI_SUPER_BRAIN_GIT')
$acquired = $false
try {
    $acquired = $mutex.WaitOne(30000)
    if (-not $acquired) { throw 'Another brain Git operation is running.' }
    git -C $BrainHome pull --rebase
    if ($LASTEXITCODE -ne 0) { throw 'git pull --rebase failed.' }
}
finally {
    if ($acquired) { $mutex.ReleaseMutex() | Out-Null }
    if ($mutex) { $mutex.Dispose() }
}
