# Gets the newest SwarmFight from GitHub, adds it to Ikemen GO and starts the game.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

if (Get-Process -Name 'Ikemen_GO*' -ErrorAction SilentlyContinue) { throw 'Close the game first, then run update.bat again.' }

$temp = Join-Path ([IO.Path]::GetTempPath()) ('swarmfight-' + [guid]::NewGuid())
New-Item -ItemType Directory $temp | Out-Null
try {
    Write-Host 'Downloading the newest SwarmFight...'
    $zip = Join-Path $temp 'update.zip'
    Invoke-WebRequest 'https://github.com/Swarmitall/SwarmFight/archive/refs/heads/main.zip' -OutFile $zip -UseBasicParsing
    Expand-Archive $zip -DestinationPath $temp
    $new = Get-ChildItem $temp -Directory | Select-Object -First 1
    Copy-Item (Join-Path $new.FullName '*') $root -Recurse -Force
} finally {
    Remove-Item $temp -Recurse -Force
}

& (Join-Path $root 'install.ps1')
