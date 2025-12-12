# PowerShell script to copy react-native-vector-icons fonts to Android
$fontsSource = "node_modules\react-native-vector-icons\Fonts"
$fontsDest = "android\app\src\main\assets\fonts"

if (Test-Path $fontsSource) {
    if (-not (Test-Path $fontsDest)) {
        New-Item -ItemType Directory -Path $fontsDest -Force | Out-Null
    }
    Copy-Item "$fontsSource\*.ttf" -Destination $fontsDest -Force
    Write-Host "Fonts copied successfully to $fontsDest" -ForegroundColor Green
} else {
    Write-Host "Error: Fonts source directory not found at $fontsSource" -ForegroundColor Red
    exit 1
}

