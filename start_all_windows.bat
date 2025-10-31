@echo off
setlocal enableextensions

REM Activate venv
if not exist venv\Scripts\activate.bat (
  echo [!] venv not found. Run: py -m venv venv && venv\Scripts\Activate && pip install -r requirements.txt
  goto :eof
)
call venv\Scripts\activate.bat

mkdir logs 2>nul

REM 1) Model service
start "ollama_service" cmd /c "python ollama_model_service.py 1>> logs\ollama_service.log 2>&1"

REM 2) Agents
start "bengali-nlp" cmd /c "python agents\bengali-nlp\main.py 1>> logs\bengali_nlp.log 2>&1"
start "code-generation" cmd /c "python agents\code-generation\main.py 1>> logs\code_gen.log 2>&1"
start "code-review" cmd /c "python agents\code-review\main.py 1>> logs\code_review.log 2>&1"
start "documentation" cmd /c "python agents\documentation\main.py 1>> logs\documentation.log 2>&1"
start "testing" cmd /c "python agents\testing\main.py 1>> logs\testing.log 2>&1"
start "deployment" cmd /c "python agents\deployment\main.py 1>> logs\deployment.log 2>&1"

REM 3) Gateway
start "gateway" cmd /c "python zombie_openai_router.py 1>> logs\gateway_manual.log 2>&1"

REM 4) Orchestrator (optional)
start "orchestrator" cmd /c "cd orchestration && ..\venv\Scripts\python -m uvicorn services.orchestrator_main:app --host 0.0.0.0 --port 8100 1>> ..\logs\orchestrator.log 2>&1"

echo Started services. Check logs/ for output.
