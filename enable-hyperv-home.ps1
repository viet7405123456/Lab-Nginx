# Run this in an elevated (Administrator) PowerShell window.
# Windows Home hides Hyper-V from the normal feature list, so DISM
# won't recognize "Microsoft-Hyper-V-All" by name. This script adds
# each Hyper-V component package directly from the servicing store,
# then enables the feature.

#Requires -RunAsAdministrator

$pkgDir = "$env:SystemRoot\servicing\Packages"
$mumFiles = Get-ChildItem -Path $pkgDir -Filter "*Hyper-V*.mum"

Write-Host "Found $($mumFiles.Count) Hyper-V package manifests." -ForegroundColor Cyan

foreach ($file in $mumFiles) {
    Write-Host "Adding package: $($file.Name)"
    dism /online /norestart /add-package:"$($file.FullName)"
}

Write-Host "`nEnabling Hyper-V feature..." -ForegroundColor Cyan
dism /online /enable-feature /featurename:Microsoft-Hyper-V-All /LimitAccess /All /NoRestart

Write-Host "`nDone. A reboot is required to finish enabling Hyper-V." -ForegroundColor Yellow
