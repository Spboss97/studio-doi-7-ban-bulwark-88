@echo off
rem Mo kho: 50 vu khi, 50 trang bi va moi ky nang, ca chieu cua trum phu
setlocal
set "G=%~dp0..\Godot\Godot_v4.8-stable_win64.exe"
rem Tep moi tai ve: Godot phai nap du an mot lan thi moi biet cac nhan vat moi
findstr /c:"Rival" "%~dp0.godot\global_script_class_cache.cfg" >nul 2>nul && goto mo
echo Lan dau mo ban nay: dang nap vu khi, doi mot chut...
start "" /wait "%G%" --headless --path "%~dp0." --import
:mo
start "" "%G%" --path "%~dp0." res://kho-do.tscn
