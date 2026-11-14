[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$SummaryFile,
    [Parameter(Mandatory=$true)][string]$Topic,
    [string]$AgentName = 'local-agent',
    [string]$BrainHome = $env:AI_BRAIN_HOME
)

if (-not $BrainHome) { $BrainHome = 'C:\Users\Administrator\ai-super-brain' }
if (-not (Test-Path -LiteralPath $SummaryFile)) { throw "Summary file not found: $SummaryFile" }

$raw = Get-Content -Raw -LiteralPath $SummaryFile
$patterns = @('ghp_', 'github_pat_', 'BEGIN OPENSSH PRIVATE KEY', 'password\s*=', 'passwd\s*=', 'Authorization:\s*Bearer', 'cookie\s*=')
foreach ($pattern in $patterns) {
    if ($raw -match $pattern) { throw "Sensitive content detected; upload stopped: $pattern" }
}

$now = Get-Date
$targetDir = Join-Path $BrainHome ("05_SESSIONS\{0}\{1}" -f $now.ToString('yyyy'), $now.ToString('MM'))
$safeTopic = ($Topic -replace '[^a-zA-Z0-9_-]', '-') -replace '-+', '-'
$safeAgent = ($AgentName -replace '[^a-zA-Z0-9_-]', '-') -replace '-+', '-'
$target = Join-Path $targetDir ("{0}-{1}-{2}.md" -f $now.ToString('yyyy-MM-dd-HHmmss'), $safeTopic, $safeAgent)
New-Item -ItemType Directory -Force -Path $targetDir | Out-Null
Copy-Item -LiteralPath $SummaryFile -Destination $target -Force

& (Join-Path $BrainHome 'tools\brain-sync.ps1') -BrainHome $BrainHome
$mutex = New-Object System.Threading.Mutex($false, 'Global\AI_SUPER_BRAIN_GIT')
$acquired = $false
try {
    $acquired = $mutex.WaitOne(30000)
    if (-not $acquired) { throw 'Another brain Git operation is running.' }
    git -C $BrainHome add -- $target
    git -C $BrainHome diff --cached --quiet
    if ($LASTEXITCODE -eq 0) { Write-Host 'No changes to commit.'; exit 0 }
    git -C $BrainHome commit -m ("Add session summary: {0}" -f $Topic)
    if ($LASTEXITCODE -ne 0) { throw 'git commit failed.' }
    git -C $BrainHome push origin main
    if ($LASTEXITCODE -ne 0) { throw 'git push failed.' }
}
finally {
    if ($acquired) { $mutex.ReleaseMutex() | Out-Null }
    if ($mutex) { $mutex.Dispose() }
}
Write-Host "Uploaded: $target"
