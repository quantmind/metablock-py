# Installs qm, the command line for the Quantmind API, on Windows:
#
#   irm https://github.com/quantmind/quantmind-clients/releases/latest/download/install.ps1 | iex
#
# QM_INSTALL_DIR is the folder to install into, %LOCALAPPDATA%\Programs\qm by default.
& {
    $ErrorActionPreference = "Stop"
    $ProgressPreference = "SilentlyContinue"
    $url = if ($env:QM_DOWNLOAD_URL) { $env:QM_DOWNLOAD_URL } else { "https://github.com/quantmind/quantmind-clients/releases/latest/download" }
    $folder = if ($env:QM_INSTALL_DIR) { $env:QM_INSTALL_DIR } else { "$env:LOCALAPPDATA\Programs\qm" }
    # Windows on ARM runs it too
    $asset = "qm-x86_64-pc-windows-msvc.exe"

    $temp = Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid())
    New-Item -ItemType Directory $temp | Out-Null
    try {
        Write-Host "Downloading $asset"
        Invoke-WebRequest "$url/SHA256SUMS" -OutFile "$temp\SHA256SUMS" -UseBasicParsing
        Invoke-WebRequest "$url/$asset" -OutFile "$temp\$asset" -UseBasicParsing
        $line = Get-Content "$temp\SHA256SUMS" | Where-Object { ($_ -split "\s+")[1] -eq $asset }
        $sum = (Get-FileHash "$temp\$asset" -Algorithm SHA256).Hash
        if (-not $line -or ($line -split "\s+")[0] -ne $sum) {
            throw "the checksum of $asset does not match"
        }
        New-Item -ItemType Directory -Force $folder | Out-Null
        Move-Item -Force "$temp\$asset" "$folder\qm.exe"
    } finally {
        Remove-Item -Recurse -Force $temp
    }
    Write-Host "Installed $(& "$folder\qm.exe" --version) in $folder"
    $path = [Environment]::GetEnvironmentVariable("Path", "User")
    if (($path -split ";") -notcontains $folder) {
        [Environment]::SetEnvironmentVariable("Path", "$path;$folder", "User")
        Write-Host "Added $folder to your PATH, open a new terminal to run qm"
    }
}
