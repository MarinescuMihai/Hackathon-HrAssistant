@echo off
echo Starting servers...

REM Start mlflow UI on port 5000
start cmd /k "cd /d C:\Users\MihaiMarinescu\OneDrive - IT Perspectives\Desktop\hackathon\Hackathon2025 && mlflow ui"

REM Wait 2 seconds
timeout /t 2 > nul

REM Start devops server on port 8001
start cmd /k "cd /d C:\Users\MihaiMarinescu\OneDrive - IT Perspectives\Desktop\hackathon\Hackathon2025\mcp && python server.py"

REM Wait 2 seconds
timeout /t 2 > nul

REM Start devops server on port 8002
start cmd /k "cd /d C:\Users\MihaiMarinescu\OneDrive - IT Perspectives\Desktop\hackathon\Hackathon2025\mcp_gmail && python server.py"

REM Wait 2 seconds
timeout /t 2 > nul

REM Start devops server on port 8003
start cmd /k "cd /d C:\Users\MihaiMarinescu\OneDrive - IT Perspectives\Desktop\hackathon\Hackathon2025\mcp_chart && python server.py"

REM Wait 2 seconds
timeout /t 2 > nul

REM Start devops server on port 8005
start cmd /k "cd /d C:\Users\MihaiMarinescu\OneDrive - IT Perspectives\Desktop\hackathon\Hackathon2025\mcp_document && python server.py"

REM Wait 2 seconds
timeout /t 2 > nul

REM Start chat server on port 8500
start cmd /k "cd /d C:\Users\MihaiMarinescu\OneDrive - IT Perspectives\Desktop\hackathon\Hackathon2025 && chainlit run chat.py -w --port 8500"

REM Wait 2 seconds
timeout /t 2 > nul

REM Start agent server on port 9000
start cmd /k "cd /d C:\Users\MihaiMarinescu\OneDrive - IT Perspectives\Desktop\hackathon\Hackathon2025 && python agent.py"

REM Wait 2 seconds
timeout /t 2 > nul

echo All servers started.
