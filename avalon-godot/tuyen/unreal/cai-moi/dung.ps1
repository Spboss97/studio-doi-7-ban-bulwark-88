# dung.ps1 : Cai made anew on this PC from the avatar in Downloads, steps than mat do toc xuong goi soi (what comes out stays here and is not sent anywhere)
$py = 'E:\ComfyUI\ComfyUI_windows_portable\python_embeded\python.exe'; $here = 'E:\AI\Avalon-Unreal\cai-moi'; New-Item -ItemType Directory -Force "$here\lam" | Out-Null; Set-Location $here
$run = "import sys, runpy; sys.path[:0] = [r'E:\AI\Avalon-Unreal\cong-cu', r'$here']; sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')"
foreach ($s in $args) {
  $t = Get-Date
  if ($s -eq 'than') { & $py -c $run than.py 'C:\Users\PC\Downloads\avatar_teste.glb' lam | Out-File "lam\$s.log" } elseif ($s -in 'goi', 'soi') { & $py -c $run "$s.py" lam ra | Out-File "lam\$s.log" } else { & $py -c $run "$s.py" lam | Out-File "lam\$s.log" }
  "$s $LASTEXITCODE $([int]((Get-Date) - $t).TotalSeconds)s"; Get-Content "lam\$s.log" -Tail 2
}
