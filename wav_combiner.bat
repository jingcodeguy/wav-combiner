@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "SCRIPT_DIR=%~dp0"
set "VENV_DIR=%SCRIPT_DIR%.venv"
set "VENV_PYTHON=%VENV_DIR%\Scripts\python.exe"
set "VENV_PYTHONW=%VENV_DIR%\Scripts\pythonw.exe"
set "APP_SCRIPT=%SCRIPT_DIR%wav_combiner.py"

if exist "%VENV_PYTHON%" (
    "%VENV_PYTHON%" -c "import tkinter, tkinterdnd2" >nul 2>&1
    if not errorlevel 1 goto :launch
)

echo Setting up WAV Combiner environment (first-time setup)...

set "BASE_PYTHON="
call :find_python_with_tk

if not defined BASE_PYTHON (
    echo.
    echo Python 3 with Tkinter was not found on this PC.
    echo.
    echo Please install the official Windows Python from:
    echo https://www.python.org/downloads/windows/
    echo.
    echo Tip: Keep "tcl/tk and IDLE" checked ^(enabled by default^),
    echo and check "Add python.exe to PATH" during installation.
    echo.
    echo Then double-click wav_combiner.bat again.
    echo.
    mshta "javascript:var sh=new ActiveXObject('WScript.Shell');sh.Popup('Python 3 with Tkinter was not found on this PC.\n\nPlease download and install Python for Windows from:\nhttps://www.python.org/downloads/windows/\n\nThen run WAV Combiner again.',0,'WAV Combiner Setup',48);close()" >nul 2>&1
    pause
    exit /b 1
)

echo Using Python: %BASE_PYTHON%

if not exist "%VENV_PYTHON%" (
    if exist "%VENV_DIR%" (
        echo Removing incompatible .venv folder...
        rmdir /s /q "%VENV_DIR%"
    )
    echo Creating virtual environment in .venv ...
    "%BASE_PYTHON%" -m venv "%VENV_DIR%"
    if errorlevel 1 goto :setup_failed
)

echo Installing tkinterdnd2...
"%VENV_PYTHON%" -m pip install --upgrade pip >nul 2>&1
"%VENV_PYTHON%" -m pip install tkinterdnd2
if errorlevel 1 goto :setup_failed

echo Setup complete.

:launch
if exist "%VENV_PYTHONW%" (
    start "" "%VENV_PYTHONW%" "%APP_SCRIPT%" %*
) else (
    "%VENV_PYTHON%" "%APP_SCRIPT%" %*
)
exit /b 0

:setup_failed
echo.
echo Setup failed. Please check your internet connection and Python installation, then try again.
pause
exit /b 1

:find_python_with_tk
REM 1. Official Python Launcher (py -3)
for /f "delims=" %%I in ('py -3 -c "import tkinter, venv, sys; print(sys.executable)" 2^>nul') do (
    if not defined BASE_PYTHON set "BASE_PYTHON=%%I"
)
if defined BASE_PYTHON exit /b 0

REM 2. Python in PATH (skip Windows Store stub automatically via import check)
for %%C in (python python3) do (
    for /f "delims=" %%I in ('where %%C 2^>nul') do (
        if not defined BASE_PYTHON (
            "%%I" -c "import tkinter, venv" >nul 2>&1
            if not errorlevel 1 set "BASE_PYTHON=%%I"
        )
    )
)
if defined BASE_PYTHON exit /b 0

REM 3. Standard python.org Windows install directories
for /d %%D in ("%LocalAppData%\Programs\Python\Python3*" "%ProgramFiles%\Python3*" "C:\Python3*") do (
    if not defined BASE_PYTHON if exist "%%~D\python.exe" (
        "%%~D\python.exe" -c "import tkinter, venv" >nul 2>&1
        if not errorlevel 1 set "BASE_PYTHON=%%~D\python.exe"
    )
)
if defined BASE_PYTHON exit /b 0

REM 4. Common Conda / Miniforge / Miniconda / Anaconda base locations
for %%P in (
    "%UserProfile%\miniforge3\python.exe"
    "%UserProfile%\mambaforge\python.exe"
    "%UserProfile%\miniconda3\python.exe"
    "%UserProfile%\anaconda3\python.exe"
    "C:\ProgramData\miniforge3\python.exe"
    "C:\ProgramData\miniconda3\python.exe"
    "C:\ProgramData\anaconda3\python.exe"
) do (
    if not defined BASE_PYTHON if exist "%%~P" (
        "%%~P" -c "import tkinter, venv" >nul 2>&1
        if not errorlevel 1 set "BASE_PYTHON=%%~P"
    )
)
exit /b 0
