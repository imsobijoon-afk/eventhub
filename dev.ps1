# راهنمای استفاده (از داخل پوشه‌ی پروژه، در PowerShell):
#   .\dev.ps1            اجرای سرور (پیش‌فرض)
#   .\dev.ps1 update     نصب نسخه‌ی جدید از Downloads\eventhub.zip بدون از دست رفتن دیتابیس، سپس اجرای سرور
#   .\dev.ps1 reset      پاک‌کردن دیتابیس و ساخت داده‌ی نمونه، سپس اجرای سرور
#   .\dev.ps1 test       اجرای تست‌ها
param(
    [ValidateSet("run", "update", "reset", "test")][string]$Action = "run",
    [string]$Zip = (Join-Path $env:USERPROFILE "Downloads\eventhub.zip")
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$env:DB_ENGINE = "sqlite"
$env:DJANGO_DEBUG = "1"
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $py)) {
    python -m venv .venv
}
# pip فقط پکیج‌های نصب‌نشده را دانلود می‌کند؛ پکیج‌های موجود دوباره دانلود نمی‌شوند
& $py -m pip install -q "Django>=5.0,<6.0" "Pillow>=10.0" "qrcode[pil]>=7.4"

if ($Action -eq "update") {
    if (-not (Test-Path $Zip)) { throw "فایل zip پیدا نشد: $Zip" }
    $tmp = Join-Path $env:TEMP "eventhub_update"
    Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
    Expand-Archive -Path $Zip -DestinationPath $tmp -Force
    # کپی روی همین پوشه؛ محیط مجازی، دیتابیس و فایل‌های آپلودی حفظ می‌شوند
    robocopy (Join-Path $tmp "eventhub") $PSScriptRoot /E /XD .venv media staticfiles __pycache__ /XF db.sqlite3 | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "کپی فایل‌ها ناموفق بود (کد $LASTEXITCODE)" }
    Remove-Item $tmp -Recurse -Force
    & $py manage.py migrate
}

if ($Action -eq "reset") {
    Remove-Item db.sqlite3 -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force media -ErrorAction SilentlyContinue
    & $py manage.py migrate
    & $py manage.py seed_demo
}

if ($Action -eq "test") {
    & $py manage.py test
    exit $LASTEXITCODE
}

& $py manage.py runserver
