# Where everything of the kit lies on this PC. Change the three lines if something stands elsewhere.
$PY    = 'E:\ComfyUI\ComfyUI_windows_portable\python_embeded\python.exe'      # any Python 3.13
$GODOT = 'E:\AI\Godot'                                                          # folder with godot*.exe
$NHA   = 'E:\AI\Bo-Quay'                                                        # films, libraries, bodies
$env:BO_QUAY_LIB = "$NHA\_thu-vien"; $env:BO_QUAY = $NHA; $env:PHIM_SO = "$NHA\_so"; $env:PHIM_TAM = "$NHA\_tam"; $env:PYTHONUTF8 = '1'
foreach ($d in $NHA, $env:BO_QUAY_LIB, $env:PHIM_SO, $env:PHIM_TAM) { if (-not (Test-Path $d)) { New-Item -ItemType Directory $d | Out-Null } }
