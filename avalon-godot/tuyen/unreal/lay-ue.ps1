# lay-ue.ps1 COMMIT : the Unreal tools of that commit into E:\AI\Avalon-Unreal (the Godot game is not touched), and the project file if there is none
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$base = "https://raw.githubusercontent.com/Spboss97/studio-doi-7-ban-bulwark-88/$($args[0])/avalon-godot/tuyen/unreal/"; $to = 'E:\AI\Avalon-Unreal'
New-Item -ItemType Directory -Force "$to\Config" | Out-Null
foreach ($f in 'khoi.py', 'do_vat.py', 'lang.py', 'oakheart.json', 'dung_map.py', 'dung_lang.py', 'nguoi.gd', 'nguoi_glb.py') { Invoke-WebRequest -UseBasicParsing -TimeoutSec 40 -OutFile "$to\$f" ($base + $f) }
if (-not (Test-Path "$to\AvalonThu.uproject")) { Invoke-WebRequest -UseBasicParsing -OutFile "$to\AvalonThu.uproject" ($base + 'AvalonThu.uproject') }
Invoke-WebRequest -UseBasicParsing -OutFile "$to\Config\DefaultEngine.ini" ($base + 'DefaultEngine.ini')
"xong: $((Get-ChildItem $to -File).Count) tep"
