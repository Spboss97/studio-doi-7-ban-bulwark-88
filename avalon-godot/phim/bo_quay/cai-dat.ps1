. "$PSScriptRoot\chung.ps1"
if (-not (Test-Path $PY)) { throw "Khong thay Python: $PY (sua dong dau trong chung.ps1)" }
Write-Host 'Tai Blender dang thu vien (khoang 400 MB)...'
& $PY -m pip install --target $env:BO_QUAY_LIB --upgrade bpy==5.3.1 pillow scipy opencv-python-headless imageio-ffmpeg
if ($LASTEXITCODE) { throw 'Tai khong xong, chay lai CAI-DAT.bat' }
$g = Get-ChildItem $GODOT -Filter '*.exe' -Recurse | Sort-Object { $_.Name -notlike '*console*' } | Select-Object -First 1
if (-not $g) { throw "Khong thay Godot trong $GODOT" }
$proj = (Resolve-Path "$PSScriptRoot\..\..").Path; $ten = @(1..10 | ForEach-Object { 'trum_{0:d2}' -f $_ }) + 'trum_gac'
foreach ($t in $ten) { if (-not (Test-Path "$env:PHIM_SO\${t}_2.bin")) { Write-Host "Xuat $t"; & $g.FullName --headless --path $proj -s phim/xuat.gd -- $env:PHIM_SO $t | Out-Null } }
Write-Host ("Xong. Than boss: {0}/22" -f (Get-ChildItem $env:PHIM_SO -Filter 'trum_*.bin').Count)
