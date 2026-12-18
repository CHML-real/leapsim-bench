@echo off
rem E7b (second round) one-click runner for Windows. Everything stays inside one folder:
rem   %USERPROFILE%\leapsim-bench\.venv      Python packages
rem   %USERPROFILE%\leapsim-bench\.ollama    portable Ollama and the models
rem Nothing is installed system-wide; delete the folder to remove it all. Safe to re-run: it resumes.
setlocal
chcp 65001 >nul
set "REPO=%USERPROFILE%\leapsim-bench"

where git >nul 2>nul || (echo [!] git is not installed. Install Git for Windows first. & goto :end)
where python >nul 2>nul || (echo [!] python is not installed. & goto :end)

if exist "%REPO%\.git" (
  echo === Updating %REPO%
  for %%D in (e7 e7_quick) do (
    if exist "%REPO%\results\%%D" (
      git -C "%REPO%" ls-files --error-unmatch "results/%%D/SUMMARY.md" >nul 2>nul || move "%REPO%\results\%%D" "%REPO%\results\%%D_local" >nul
    )
  )
  git -C "%REPO%" pull --ff-only || goto :end
) else (
  echo === Cloning into %REPO%
  git clone https://github.com/CHML-real/leapsim-bench.git "%REPO%" || goto :end
)
cd /d "%REPO%"

rem ---- Python virtual environment
if not exist ".venv\Scripts\python.exe" (
  echo === Creating virtual environment
  python -m venv .venv || goto :end
)
set "PY=%REPO%\.venv\Scripts\python.exe"
"%PY%" -m pip install --upgrade pip -q
"%PY%" -m pip install -r requirements.txt -q || goto :end

rem ---- Portable Ollama inside the folder (no installer, no system service)
set "OLL=%REPO%\.ollama"
set "OLLAMA_MODELS=%OLL%\models"
set "OLLAMA_HOST=127.0.0.1:11435"
if not exist "%OLL%\ollama.exe" (
  echo === Downloading portable Ollama (about 1-2 GB, once)
  mkdir "%OLL%" 2>nul
  curl -L --fail -o "%OLL%\ollama.zip" https://github.com/ollama/ollama/releases/latest/download/ollama-windows-amd64.zip || goto :end
  tar -xf "%OLL%\ollama.zip" -C "%OLL%" || goto :end
  del "%OLL%\ollama.zip"
)
echo === Starting portable Ollama on %OLLAMA_HOST%
start "e7-ollama" /min "%OLL%\ollama.exe" serve
timeout /t 5 >nul
"%OLL%\ollama.exe" list >nul 2>nul || (timeout /t 10 >nul)

for %%M in (qwen2.5:7b llama3.1:8b gemma2:9b) do (
  echo === Pulling %%M into %OLLAMA_MODELS%
  "%OLL%\ollama.exe" pull %%M || goto :stop
)

echo === Smoke test (about 1,730 requests)
"%PY%" scripts\run_e7.py --host http://%OLLAMA_HOST% --config configs\e7b_quick.json --out results\e7b_quick || goto :stop
"%PY%" scripts\analyze_e7.py --results results\e7b_quick || goto :stop
echo Smoke test summary: %REPO%\results\e7b_quick\SUMMARY.md

echo === Full run (3 models x 14,400 requests; resumable - close this window to stop, run again to continue)
"%PY%" scripts\run_e7.py --host http://%OLLAMA_HOST% --config configs\e7b.json --out results\e7b || goto :stop
"%PY%" scripts\analyze_e7.py --results results\e7b || goto :stop
echo.
echo Done. Results: %REPO%\results\e7b\SUMMARY.md

:stop
echo === Stopping portable Ollama
powershell -NoProfile -Command "Get-Process ollama -ErrorAction SilentlyContinue | Where-Object { $_.Path -like '%OLL%*' } | Stop-Process -Force"

:end
echo.
pause
