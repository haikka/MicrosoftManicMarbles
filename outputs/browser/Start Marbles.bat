@echo off
setlocal
pushd "%~dp0"
set "PYTHONUTF8=1"
py -3 -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>&1
if not errorlevel 1 (
    py -3 launch.py
    goto finished
)
python -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>&1
if not errorlevel 1 (
    python launch.py
    goto finished
)
python3 -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>&1
if not errorlevel 1 (
    python3 launch.py
    goto finished
)
echo Python 3 is needed to start Marbles.
echo Install it from https://www.python.org/downloads/ and try again.
pause
popd
exit /b 1
:finished
if errorlevel 1 pause
popd
