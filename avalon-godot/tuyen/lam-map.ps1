# lam-map.ps1 CHAPTERS [more] : the hired builder (Qwen3-8B on the graphics card, four maps at a time) furnishes the maps of these chapters, e.g. lam-map.ps1 1-2 --rest
$env:PYTHONIOENCODING = 'utf-8'; & 'E:\ComfyUI\ComfyUI_windows_portable\python_embeded\python.exe' -B "$PSScriptRoot\lam_map.py" @args
