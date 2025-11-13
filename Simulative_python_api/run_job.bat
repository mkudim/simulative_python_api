@echo off
REM --- ставим консоль в UTF-8, чтобы не было кракозябр ---
chcp 65001 >NUL

REM --- переходим в папку проекта (где лежит этот .bat) ---
cd /d "%~dp0"

REM --- активируем виртуальное окружение ---
call .venv\Scripts\activate.bat || (echo [ERR] cannot activate venv & pause & exit /b 1)

REM --- запускаем из каталога src, чтобы импорты api/db/... работали ---
pushd src

REM если у тебя main.py в src: запускаем как модуль main
python -m main
set EXITCODE=%ERRORLEVEL%

popd

echo ExitCode=%EXITCODE%
pause
exit /b %EXITCODE%
