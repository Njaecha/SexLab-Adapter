$ErrorActionPreference = "Continue"

$env:PATH = "C:\Program Files (x86)\Microsoft Visual Studio\Installer;D:\Development\tools;" + $env:PATH

$vs = "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools"
Import-Module (Join-Path $vs "Common7\Tools\Microsoft.VisualStudio.DevShell.dll")
Enter-VsDevShell -VsInstallPath $vs -SkipAutomaticLocation -DevCmdArguments "-arch=x64 -host_arch=x64"

$env:VCPKG_ROOT = "D:\Development\vcpkg"

$tmp = Join-Path $PSScriptRoot "build\tmp"
New-Item -ItemType Directory -Force $tmp | Out-Null
$env:TEMP = $tmp
$env:TMP = $tmp
Set-Location $PSScriptRoot

cmake --preset build-release-msvc
if ($LASTEXITCODE -ne 0) { Write-Host "CONFIGURE FAILED ($LASTEXITCODE)"; exit $LASTEXITCODE }

cmake --build --preset release-msvc -- -k 0
exit $LASTEXITCODE
