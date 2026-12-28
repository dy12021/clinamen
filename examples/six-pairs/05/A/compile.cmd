@echo off
setlocal
pushd "%~dp0"
set "TEMP=%~dp0"
set "TMP=%~dp0"
where cl.exe >nul 2>&1
if not errorlevel 1 goto :build
set "VSW=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
for /f "tokens=* usebackq" %%i in (`"%VSW%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "VSPATH=%%i"
if not defined VSPATH (
  echo Please install Visual Studio's C++ tools for x64.
  exit /b 1
)
call "%VSPATH%\Common7\Tools\VsDevCmd.bat" -arch=x64 -no_logo
if errorlevel 1 exit /b 1

:build
cl.exe /nologo /EHsc /std:c++17 /utf-8 /O2 /wd4244 /wd4305 /wd4267 /fp:fast /arch:AVX2 /DNDEBUG film.cpp /Fe:city.exe
set "RESULT=%ERRORLEVEL%"
popd
exit /b %RESULT%
