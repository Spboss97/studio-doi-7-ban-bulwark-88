# thi-cung-luc.ps1 : all candidates sit the exam, two at a time on the one graphics card (what fits in its memory together)
$here = $PSScriptRoot; $py = 'E:\ComfyUI\ComfyUI_windows_portable\python_embeded\python.exe'; $m = 'C:\Users\PC\Doi7-Studio-19\models'; $env:PYTHONIOENCODING = 'utf-8'
New-Item -ItemType Directory -Force "$here\bai" | Out-Null
$sets = @( @(@('Qwen3.5-9B-Q4_K_M.gguf', 'qwen35-9b'), @('qa.gguf', 'qwen3-4b')), @(@('Qwen3-8B-Q4_K_M.gguf', 'qwen3-8b'), @('coder.gguf', 'coder-7b')), @(, @('Qwen3-8B-Q4_K_M.gguf', 'qwen3-8b', '--keep')) )
if ($args.Count) { $sets = @(, $sets[[int]$args[0] - 1]) }   # 1 or 2: only that pair; 3: the one who was hired, its maps go into the game
if (-not $args.Count) { $sets = $sets[0, 1] }
foreach ($set in $sets) {
  $port = 8123; $run = @()
  foreach ($c in $set) { $env:PORT = $port; $port++; $run += Start-Process $py -ArgumentList (@('-B', "$here\tuyen.py", "$m\$($c[0])", $c[1], '--rounds', '3') + @($c | Select-Object -Skip 2)) -NoNewWindow -PassThru -RedirectStandardOutput "$here\bai\$($c[1]).txt" -RedirectStandardError "$here\bai\$($c[1]).err.txt" }
  $run | Wait-Process
  foreach ($c in $set) { Get-Content "$here\bai\$($c[1]).txt"; Get-Content "$here\bai\$($c[1]).err.txt" -Tail 4 }
}
