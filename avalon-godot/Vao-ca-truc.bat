@echo off
rem Goi nhan vien vao ca: lam viec khong can mang, khong can quan ly
set P=%~dp0..\..\ComfyUI\ComfyUI_windows_portable\python_embeded
set PYTHONUTF8=1
if exist "%P%\pythonw.exe" (start "" /belownormal "%P%\pythonw.exe" -B "%~dp0tuyen\ca-truc.py" lam) else (start "Ca truc" /min /belownormal "%P%\python.exe" -B "%~dp0tuyen\ca-truc.py" lam)
