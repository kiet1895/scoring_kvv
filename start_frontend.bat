@echo off
echo Starting scoring_k frontend...
set "PATH=C:\Program Files\Microsoft Visual Studio\18\Community\MSBuild\Microsoft\VisualStudio\NodeJs;%PATH%"
cd /d "%~dp0frontend"
if not exist node_modules (
    echo Installing npm packages...
    call npm install
)
echo.
echo Frontend running at http://localhost:5173
echo.
call npm run dev
