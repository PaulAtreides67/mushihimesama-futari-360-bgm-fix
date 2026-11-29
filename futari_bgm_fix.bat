@echo off
set FUTARI_BGM_FIX_BAT=1
where py >nul 2>nul
if %ERRORLEVEL%==0 (
  py -3 "%~dp0futari_bgm_fix.py" %*
) else (
  python "%~dp0futari_bgm_fix.py" %*
)
pause
