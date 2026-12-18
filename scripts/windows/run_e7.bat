@echo off
rem E7 one-click runner for Windows: clone/update leapsim-bench, install, pull models,
rem run the smoke test, then the full run, and write the summaries. Safe to re-run: it resumes.
setlocal
chcp 65001 >nul
set "REPO=%USERPROFILE%\leapsim-bench"

where git >nul 2>nul || (echo [!] git is not installed. Install Git for Windows first. & goto :end)
where python >nul 2>nul || (echo [!] python is not installed. & goto :end)
where ollama >nul 2>nul || (echo [!] Ollama is not installed. Install it from ollama.com, then run this again. & goto :end)

if exist "%REPO%\.git" (
  echo === Updating %REPO%
  git -C "%REPO%" pull --ff-only || goto :end
) else (
  echo === Cloning into %REPO%
  git clone https://github.com/CHML-real/leapsim-bench.git "%REPO%" || goto :end
)
cd /d "%REPO%"

if not exist ".venv\Scripts\python.exe" (
  echo === Creating virtual environment
  python -m venv .venv || goto :end
)
set "PY=%REPO%\.venv\Scripts\python.exe"
"%PY%" -m pip install --upgrade pip -q
"%PY%" -m pip install -r requirements.txt -q || goto :end

echo === Checking that Ollama is running
ollama list >nul 2>nul || (start "" /min ollama serve & timeout /t 5 >nul)

for %%M in (qwen2.5:7b llama3.1:8b gemma2:9b) do (
  echo === Pulling %%M
  ollama pull %%M || goto :end
)

echo === Smoke test (about 1,150 requests)
"%PY%" scripts\run_e7.py --config configs\e7_quick.json --out results\e7_quick || goto :end
"%PY%" scripts\analyze_e7.py --results results\e7_quick || goto :end
echo Smoke test summary: %REPO%\results\e7_quick\SUMMARY.md

echo === Full run (3 models x 12,960 requests; resumable - close this window to stop, run again to continue)
"%PY%" scripts\run_e7.py || goto :end
"%PY%" scripts\analyze_e7.py || goto :end
echo.
echo Done. Results: %REPO%\results\e7\SUMMARY.md

:end
echo.
pause
