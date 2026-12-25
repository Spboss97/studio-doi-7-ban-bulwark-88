# lay-ue.ps1 COMMIT : the Unreal tools of that commit into E:\AI\Avalon-Unreal (the Godot game is not touched), and the project file if there is none
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$base = "https://raw.githubusercontent.com/Spboss97/studio-doi-7-ban-bulwark-88/$($args[0])/avalon-godot/tuyen/unreal/"; $to = 'E:\AI\Avalon-Unreal'
New-Item -ItemType Directory -Force "$to\Config" | Out-Null
foreach ($f in 'khoi.py', 'do_vat.py', 'lang.py', 'oakheart.json', 'dung_map.py', 'dung_lang.py', 'nguoi.gd', 'nguoi_glb.py', 'xuat.gd', 'goi_glb.py', 'dung_ban.py', 'goc.gd', 'goc.json') { Invoke-WebRequest -UseBasicParsing -TimeoutSec 40 -OutFile "$to\$f" ($base + $f) }
New-Item -ItemType Directory -Force "$to\cai" | Out-Null
foreach ($f in 'vai.py', 'than.py', 'do.py', 'toc.py', 'xuong.py', 'goi.py', 'soi.py', 'dung_cai.py', 'mo_cai.py', 'dung.ps1') { Invoke-WebRequest -UseBasicParsing -TimeoutSec 40 -OutFile "$to\cai\$f" ($base + 'cai/' + $f) }
New-Item -ItemType Directory -Force "$to\cai-moi" | Out-Null      # the new Cai, apart from the old one
foreach ($f in 'vai.py', 'than.py', 'mat.py', 'do.py', 'toc.py', 'xuong.py', 'goi.py', 'soi.py', 'dung_cai.py', 'mo_cai.py', 'dung.ps1') { Invoke-WebRequest -UseBasicParsing -TimeoutSec 40 -OutFile "$to\cai-moi\$f" ($base + 'cai-moi/' + $f) }
New-Item -ItemType Directory -Force "$to\di" | Out-Null      # Cai walks
foreach ($f in (Invoke-WebRequest -UseBasicParsing -TimeoutSec 40 ($base + 'di/tep.txt')).Content.Trim().Split(' ')) { Invoke-WebRequest -UseBasicParsing -TimeoutSec 40 -OutFile "$to\di\$f" ($base + 'di/' + $f) }
if (-not (Test-Path "$to\AvalonThu.uproject")) { Invoke-WebRequest -UseBasicParsing -OutFile "$to\AvalonThu.uproject" ($base + 'AvalonThu.uproject') }
Invoke-WebRequest -UseBasicParsing -OutFile "$to\Config\DefaultEngine.ini" ($base + 'DefaultEngine.ini')
"xong: $((Get-ChildItem $to -File).Count) tep"
$me = 'E:\AI\lay-ue.ps1'; Invoke-WebRequest -UseBasicParsing -OutFile $me ($base + 'lay-ue.ps1')
