[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Source,
    [string]$Label = 'legacy-import',
    [string]$BrainHome = $env:AI_BRAIN_HOME
)

if (-not $BrainHome) { $BrainHome = 'C:\Users\Administrator\ai-super-brain' }
if (-not (Test-Path -LiteralPath $Source)) { throw "Source not found: $Source" }
$safeLabel = ($Label -replace '[^a-zA-Z0-9_-]', '-') -replace '-+', '-'
$dest = Join-Path $BrainHome ("00_INBOX\imported\{0}" -f $safeLabel)
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item -LiteralPath $Source -Destination $dest -Recurse -Force
& (Join-Path $BrainHome 'tools\brain-sync.ps1') -BrainHome $BrainHome
git -C $BrainHome add -- 00_INBOX/imported/$safeLabel
git -C $BrainHome commit -m ("Import historical records: {0}" -f $safeLabel)
git -C $BrainHome push origin main
Write-Host "Imported to: $dest"
