# Downloads Ikemen GO from its official GitHub releases and adds the SwarmFight fighters and stage.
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
    Invoke-WebRequest $asset.browser_download_url -OutFile $zip -UseBasicParsing
    Write-Host 'Unzipping...'
    Expand-Archive $zip -DestinationPath $game -Force
    Remove-Item $zip
    $exe = Find-Exe
    if (-not $exe) { throw 'The download did not contain the game program.' }
}
$base = $exe.DirectoryName

Write-Host 'Adding the SwarmFight fighters and stage...'
$order = 'Rikuto', 'Shiori', 'Gantetsu', 'Hayate', 'Vorrak'
$fighters = @($order) + @(Get-ChildItem (Join-Path $root 'chars') -Directory | ForEach-Object { $_.Name } | Where-Object { $order -notcontains $_ })
foreach ($name in $fighters) {
    $chars = Join-Path $base "chars\$name"
    New-Item -ItemType Directory -Force $chars | Out-Null
    Copy-Item (Join-Path $root "chars\$name\*") $chars -Force
}
$stages = Join-Path $base 'stages'
New-Item -ItemType Directory -Force $stages | Out-Null
Copy-Item (Join-Path $root 'stages\*') $stages -Force

$select = Join-Path $base 'data\select.def'
if (-not (Test-Path $select)) { throw "Could not find $select" }
if (-not (Test-Path "$select.backup")) { Copy-Item $select "$select.backup" }
# drop lines from an earlier run, then add ours again
$ours = '^\s*(' + ($fighters -join '|') + ')\b|^\s*stages/SunsetShrine\.def'
$out = New-Object System.Collections.Generic.List[string]
$found = $false
foreach ($line in [IO.File]::ReadAllLines($select)) {
    if ($line -match $ours) { continue }
    $out.Add($line)
    if ($line -match '^\s*\[Characters\]') {
        $found = $true
        foreach ($name in $fighters) { $out.Add("$name, stages/SunsetShrine.def") }
    }
    if ($line -match '^\s*\[ExtraStages\]') { $out.Add('stages/SunsetShrine.def') }
}
if (-not $found) { throw 'select.def has no [Characters] section.' }
[IO.File]::WriteAllLines($select, $out.ToArray())

Write-Host ''
Write-Host "Done. Start the game with: $($exe.FullName)"
Start-Process $exe.FullName -WorkingDirectory $base
