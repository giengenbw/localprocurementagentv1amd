@echo off
set ROOT=D:\LocalProcurementAI
for /r "%ROOT%\runtime" %%F in (llama-server.exe) do set SERVER=%%F
if not defined SERVER echo llama-server.exe not found. Run install_user.ps1 first. & pause & exit /b 1
"%SERVER%" -m "%ROOT%\models\Qwen3-1.7B-Q4_K_M.gguf" --host 127.0.0.1 --port 8080 -c 4096 -t 6 -ngl 0 --jinja
