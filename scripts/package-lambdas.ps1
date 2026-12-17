$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..")
$build = Join-Path $root "build"
New-Item -ItemType Directory -Force -Path $build | Out-Null
foreach ($name in @("ingestion","validation","status","notifications")) {
    $target = Join-Path $build "$name.zip"
    if (Test-Path $target) { Remove-Item $target }
    Compress-Archive -Path (Join-Path $root "aws/lambda/$name/handler.py") -DestinationPath $target
}
