@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "selector="
if defined MCGS_PYTHON (
    set "candidate=%MCGS_PYTHON%"
    call :probe
    if not errorlevel 1 goto run
    >&2 echo Invalid MCGS_PYTHON. Set it to a CPython 3.14.x python.exe or clear it.
    exit /b 2
)
for /f "delims=" %%P in ('where.exe python.exe 2^>nul') do (
    set "candidate=%%P"
    call :probe
    if not errorlevel 1 goto run
)
set "selector=-3.14"
for /f "delims=" %%P in ('where.exe py.exe 2^>nul') do (
    set "candidate=%%P"
    call :probe
    if not errorlevel 1 goto run
)
>&2 echo Install CPython 3.14.x: winget install -e --id Python.Python.3.14
>&2 echo PowerShell example: $env:MCGS_PYTHON = 'D:\Python 314\python.exe'
exit /b 2

:probe
"%candidate%" %selector% -I -S -c "import sys; sys.exit(not (sys.implementation.name == 'cpython' and sys.version_info[:2] == (3,14)))" >nul 2>nul
exit /b %errorlevel%

:run
"%candidate%" %selector% -X utf8 "%~dp0launch.py" %*
exit /b %errorlevel%
