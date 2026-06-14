@echo off
REM Push phy-learning to GitHub (run after: gh auth login)

set GH=%ProgramFiles%\GitHub CLI\gh.exe
if not exist "%GH%" set GH=gh

cd /d %~dp0

"%GH%" auth status
if errorlevel 1 (
  echo Please run: gh auth login
  exit /b 1
)

"%GH%" repo view frankfan1111/phy-learning >nul 2>&1
if errorlevel 1 (
  echo Creating public repo frankfan1111/phy-learning ...
  "%GH%" repo create phy-learning --public --source=. --remote=origin --description "4-month PHY engineer learning project: simulations, fixed-point C, AI channel estimation"
) else (
  git remote get-url origin >nul 2>&1
  if errorlevel 1 git remote add origin https://github.com/frankfan1111/phy-learning.git
)

git branch -M main
git push -u origin main

echo.
echo Done! Repo: https://github.com/frankfan1111/phy-learning
