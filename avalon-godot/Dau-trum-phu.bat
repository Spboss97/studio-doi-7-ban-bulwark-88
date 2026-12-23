@echo off
rem Danh thu tung trum phu: go so chuong 1 den 10
setlocal
set "G=%~dp0..\Godot\Godot_v4.8-stable_win64.exe"
rem Tep moi tai ve: Godot phai nap du an mot lan thi moi biet cac nhan vat moi
findstr /c:"Rival" "%~dp0.godot\global_script_class_cache.cfg" >nul 2>nul && goto hoi
echo Lan dau mo ban nay: dang nap trum phu, doi mot chut...
start "" /wait "%G%" --headless --path "%~dp0." --import
:hoi
echo.
echo  1 Bu Nhin Khong Ngu       6 Nang Mui Tau
echo  2 Soi Rong Dem Chin       7 Giap Tram Chu
echo  3 Cua Cong Mo             8 Ma Mut Cong Trong
echo  4 Chui Nuot Den           9 Ret Than
echo  5 Nguoi Danh Chuong Cam  10 Cai Trong Guong
echo.
set "TRUMPHU="
set /p "TRUMPHU=Danh voi trum so may (1-10, Enter de thoi): "
if not defined TRUMPHU exit /b
for %%n in (1 2 3 4 5 6 7 8 9 10) do if "%TRUMPHU%"=="%%n" goto mo
echo Chi go so tu 1 den 10.
goto hoi
:mo
start "" /wait "%G%" --path "%~dp0." res://main.tscn -- play
goto hoi
