@echo off
cd /d "%~dp0"
echo 1. Trai ben dam lay (Claude dung)
echo 2. Cho ca
echo 3. Lo ren hoang
echo 4. Ben do
set /p n=Chon map (1-4): 
set f=trai-dam-lay
if "%n%"=="2" set f=cho-ca
if "%n%"=="3" set f=lo-ren-hoang
if "%n%"=="4" set f=ben-do
start "" "..\Godot\Godot_v4.8-stable_win64.exe" --path . -- res://maps/%f%.json
