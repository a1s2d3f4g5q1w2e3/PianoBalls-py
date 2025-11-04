@echo off
cd "%~dp0"
echo I will delete the old build folders first...
if exist "%~dp0\build" rd build /q /s
if exist "%~dp0\dist" rd dist /q /s
if exist "%~dp0\build" goto no_remove_build
if exist "%~dp0\dist" goto no_remove_dist
echo ... folders deleted.
:: Get the date (YYYYMMDD)
for /f "tokens=2-4 delims=/ " %%a in ('echo %DATE%') do set TODAY=%%c%%a%%b

:: Get the time (HHMMSS)
for /f "tokens=1-2 delims=: " %%a in ('echo %TIME%') do set NOW=%%a%%b

:: Combine both to get YYYYMMDD_HHmmss
set TIMESTAMP=%TODAY%_%NOW%

echo %TIMESTAMP%

CALL pyinstaller --onedir --name PianoBalls%TIMESTAMP% --paths=..\20250423-MIDICSVProcessing --add-data "resources;resources" pianoballs.py
goto EOF

:no_remove_build
echo Couldn't remove the build folder. Quitting compilation.
goto EOF

:no_remove_dist
echo Couldn't remove the dist folder. Quitting compilation.
goto EOF


:EOF
pause