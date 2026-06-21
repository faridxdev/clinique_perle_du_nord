param(
    [string]$OutDir = "static/vendor"
)

$webfontsDir = Join-Path $OutDir "webfonts"
Write-Host "Creating webfonts directory: $webfontsDir"
New-Item -ItemType Directory -Force -Path $webfontsDir | Out-Null

$webfonts = @(
    @{ url = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/webfonts/fa-brands-400.woff2'; name = 'fa-brands-400.woff2' },
    @{ url = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/webfonts/fa-brands-400.ttf'; name = 'fa-brands-400.ttf' },
    @{ url = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/webfonts/fa-regular-400.woff2'; name = 'fa-regular-400.woff2' },
    @{ url = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/webfonts/fa-regular-400.ttf'; name = 'fa-regular-400.ttf' },
    @{ url = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/webfonts/fa-solid-900.woff2'; name = 'fa-solid-900.woff2' },
    @{ url = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/webfonts/fa-solid-900.ttf'; name = 'fa-solid-900.ttf' },
    @{ url = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/webfonts/fa-v4compatibility.woff2'; name = 'fa-v4compatibility.woff2' },
    @{ url = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/webfonts/fa-v4compatibility.ttf'; name = 'fa-v4compatibility.ttf' }
)

Write-Host "`nDownloading Font Awesome webfonts..."
foreach ($wf in $webfonts) {
    $out = Join-Path $webfontsDir $wf.name
    Write-Host "Downloading $($wf.name)..."
    try {
        Invoke-WebRequest -Uri $wf.url -OutFile $out -UseBasicParsing -ErrorAction Stop
        Write-Host "  [OK] Downloaded $($wf.name)"
    } catch {
        Write-Warning "Failed to download $($wf.name): $($_.Exception.Message)"
    }
}

Write-Host "`nDone! Font Awesome webfonts are now in $webfontsDir"

