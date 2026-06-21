param(
    [string]$OutDir = "static/vendor"
)

Write-Host "Ensuring output directory exists: $OutDir"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

# Each entry can have either a single 'url' or multiple 'urls' (array) to try in order.
$files = @(
    @{ url = 'https://cdn.jsdelivr.net/npm/daisyui@4.12.10/dist/full.min.css'; name = 'daisyui.full.min.css' },
    @{ url = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/css/all.min.css'; name = 'fontawesome.all.min.css' },
    @{ url = 'https://unpkg.com/aos@2.3.1/dist/aos.css'; name = 'aos.css' },
    @{ url = 'https://unpkg.com/aos@2.3.1/dist/aos.js'; name = 'aos.js' },
    # FullCalendar: try multiple candidate paths because some CDN filenames differ between versions
    @{ urls = @(
            'https://cdn.jsdelivr.net/npm/fullcalendar@6.1.15/main.min.css',
            'https://cdn.jsdelivr.net/npm/fullcalendar@6.1.15/main.css',
            'https://cdn.jsdelivr.net/npm/fullcalendar@6.1.15/index.global.min.css',
            'https://unpkg.com/fullcalendar@6.1.15/main.min.css'
        ); name = 'fullcalendar.min.css' },
    @{ urls = @(
            'https://cdn.jsdelivr.net/npm/fullcalendar@6.1.15/index.global.min.js',
            'https://cdn.jsdelivr.net/npm/fullcalendar@6.1.15/main.min.js',
            'https://unpkg.com/fullcalendar@6.1.15/main.min.js'
        ); name = 'fullcalendar.min.js' },
    @{ url = 'https://unpkg.com/@lottiefiles/lottie-player@latest/dist/lottie-player.js'; name = 'lottie-player.js' }
)

# Font Awesome webfonts - required for icons to display
$webfontsDir = Join-Path $OutDir "webfonts"
Write-Host "Ensuring webfonts directory exists: $webfontsDir"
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

foreach ($f in $files) {
    $out = Join-Path $OutDir $f.name
    if ($f.ContainsKey('urls')) {
        $downloaded = $false
        foreach ($candidate in $f.urls) {
            Write-Host "Trying $candidate -> $out"
            try {
                Invoke-WebRequest -Uri $candidate -OutFile $out -UseBasicParsing -ErrorAction Stop
                Write-Host "Downloaded $candidate"
                $downloaded = $true
                break
            } catch {
                Write-Warning ("Failed to download {0}: {1}" -f $candidate, $_.Exception.Message)
            }
        }
        if (-not $downloaded) {
            Write-Warning "All attempts failed for $($f.name)."
        }
    } else {
        Write-Host "Downloading $($f.url) -> $out"
        try {
            Invoke-WebRequest -Uri $f.url -OutFile $out -UseBasicParsing -ErrorAction Stop
        } catch {
            Write-Warning ("Failed to download {0}: {1}" -f $f.url, $_.Exception.Message)
        }
    }
}

# Download Font Awesome webfonts
Write-Host "`nDownloading Font Awesome webfonts..."
foreach ($wf in $webfonts) {
    $out = Join-Path $webfontsDir $wf.name
    Write-Host "Downloading $($wf.url) -> $out"
    try {
        Invoke-WebRequest -Uri $wf.url -OutFile $out -UseBasicParsing -ErrorAction Stop
        Write-Host "  [OK] Downloaded $($wf.name)"
    } catch {
        Write-Warning ("Failed to download {0}: {1}" -f $wf.url, $_.Exception.Message)
    }
}

Write-Host "Done. Please collect the files in $OutDir and ensure they are served by Django (they are under static/)."
