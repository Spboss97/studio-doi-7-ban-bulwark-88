# lay-lang.ps1 COMMIT : Oakheart into the Godot game. Adds only new things: the folder lang and Lang-Oakheart.bat; no file of the game is changed
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$base = "https://raw.githubusercontent.com/Spboss97/studio-doi-7-ban-bulwark-88/$($args[0])/avalon-godot/"; $to = 'E:\AI\Avalon-Godot'
New-Item -ItemType Directory -Force "$to\lang" | Out-Null
foreach ($f in 'lang/chuan_bi.py', 'lang/nau.gd', 'lang/chat.gd', 'lang/oakheart.gd', 'lang/oakheart.tscn', 'lang/kin.py', 'Lang-Oakheart.bat') { Invoke-WebRequest -UseBasicParsing -TimeoutSec 40 -OutFile "$to\$f" ($base + $f) }
foreach ($b in 'linh_gac', 'chu_tap_hoa', 'chu_duoc', 'chu_giap', 'lai_buon', 'npc_01', 'tho_ren', 'bram', 'cai') { "$b $(Test-Path "$to\nhan-vat\$b.res")" }
