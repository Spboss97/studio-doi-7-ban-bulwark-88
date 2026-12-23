@echo off
rem Mo game Avalon: menu 100 map
if exist "%~dp0ban-choi\Avalon.exe" (start "" "%~dp0ban-choi\Avalon.exe") else (start "" "%~dp0..\Godot\Godot_v4.8-stable_win64.exe" --path "%~dp0.")
