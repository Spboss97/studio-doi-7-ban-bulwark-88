# lay-rung.ps1 COMMIT : the tools of the forest map of that commit into E:\AI\Avalon-Rung
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'; $to = 'E:\AI\Avalon-Rung'
$base = "https://raw.githubusercontent.com/Spboss97/studio-doi-7-ban-bulwark-88/$($args[0])/avalon-godot/tuyen/unreal/"
foreach ($f in 'nghe.py', 'nhap.py', 'rung.py', 'rong.py', 'qua.py', 'trong.py', 'det.py', 'vach.py', 'dung_rong.py', 'chat.py', 'dung_rung.py', 'chup.py', 'cay.py', 'may.json', 'lay-rung.ps1', 'la.py', 'ngam.py', 'anh12.py', 'noi.py', 'hoa.py', 'dau-vach.py', 'treo.py', 'nha.py', 'nha_trong.py', 'nha_do.txt', 'thu.py', 'dong.py', 'dung_nha.py', 'xem_nha.py') { try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 40 -OutFile "$to\$f" ($base + 'rung/' + $f); "ok $f" } catch { "THIEU $f" } }
foreach ($f in 'khoi.py', 'do_vat.py') { Invoke-WebRequest -UseBasicParsing -TimeoutSec 40 -OutFile "$to\$f" ($base + $f); "ok $f" }
