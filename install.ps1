# Downloads Ikemen GO from its official GitHub releases and adds Rikuto to it.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$game = Join-Path $root 'Ikemen_GO'

function Find-Exe {
    if (Test-Path $game) { Get-ChildItem $game -Recurse -Filter 'Ikemen_GO*.exe' | Select-Object -First 1 }
}

$exe = Find-Exe
if (-not $exe) {
    Write-Host 'Looking up the latest Ikemen GO release...'
    $release = Invoke-RestMethod 'https://api.github.com/repos/ikemen-engine/Ikemen-GO/releases/latest' -Headers @{ 'User-Agent' = 'SwarmFight' }
    $asset = $release.assets | Where-Object { $_.name -like '*Windows*.zip' } | Select-Object -First 1
    if (-not $asset) { throw 'No Windows download found. Get it by hand: https://github.com/ikemen-engine/Ikemen-GO/releases' }
    $zip = Join-Path $root $asset.name
    Write-Host "Downloading $($asset.name) (this can take a few minutes)..."
    Invoke-WebRequest $asset.browser_download_url -OutFile $zip
    Write-Host 'Unzipping...'
    Expand-Archive $zip -DestinationPath $game -Force
    Remove-Item $zip
    $exe = Find-Exe
    if (-not $exe) { throw 'The download did not contain the game program.' }
}
$base = $exe.DirectoryName

Write-Host 'Adding Rikuto...'
$chars = Join-Path $base 'chars\Rikuto'
New-Item -ItemType Directory -Force $chars | Out-Null
Copy-Item (Join-Path $root 'chars\Rikuto\*') $chars -Force

$select = Join-Path $base 'data\select.def'
if (-not (Test-Path $select)) { throw "Could not find $select" }
$lines = @([IO.File]::ReadAllLines($select))
if (-not ($lines -match '^\s*Rikuto\b')) {
    $i = 0
    while ($i -lt $lines.Count -and $lines[$i] -notmatch '^\s*\[Characters\]') { $i++ }
    if ($i -ge $lines.Count) { throw 'select.def has no [Characters] section.' }
    Copy-Item $select "$select.backup" -Force
    $new = $lines[0..$i] + 'Rikuto'
    if ($i + 1 -lt $lines.Count) { $new += $lines[($i + 1)..($lines.Count - 1)] }
    [IO.File]::WriteAllLines($select, [string[]]$new)
}

Write-Host ''
Write-Host "Done. Start the game with: $($exe.FullName)"
Start-Process $exe.FullName -WorkingDirectory $base
