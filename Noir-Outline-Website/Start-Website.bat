@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
  py -3 "%~dp0start_server.py"
  goto done
)
where python >nul 2>nul
if not errorlevel 1 (
  python "%~dp0start_server.py"
  goto done
)
echo Python 3 was not found. You can open site\index.html on this PC without Python.
echo To serve the website over Wi-Fi, install Python from https://www.python.org/downloads/windows/ and run this launcher again.
:done
pause
