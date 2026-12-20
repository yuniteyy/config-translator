@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
py -c "import sys" >nul 2>&1
if not errorlevel 1 (
    set "PY_CMD=py"
    goto ready
)
python -c "import sys" >nul 2>&1
if not errorlevel 1 (
    set "PY_CMD=python"
    goto ready
)
echo Python not found. Install Python and try py --version.
if "%~1"=="" pause
exit /b 1

:ready
if /i "%~1"=="install" goto install
%PY_CMD% -c "import lark, yaml" >nul 2>&1
if errorlevel 1 goto missing
if "%~1"=="" goto menu
%PY_CMD% -m src.demo %*
exit /b %errorlevel%

:menu
%PY_CMD% -m src.demo
set "RESULT=%errorlevel%"
if not "%RESULT%"=="0" pause
exit /b %RESULT%

:missing
echo Missing dependencies. Run: run.bat install
if "%~1"=="" pause
exit /b 1

:install
%PY_CMD% -m pip install -r requirements.txt
exit /b %errorlevel%
