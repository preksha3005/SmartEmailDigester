@echo off
REM Prepare project for GitHub deployment
REM This script removes sensitive data and prepares the project for submission

echo ========================================
echo Preparing Inbox Whisperer for GitHub
echo ========================================
echo.

echo [1/5] Removing sensitive configuration files...
if exist config\config.yaml (
    del config\config.yaml
    echo   ✓ Removed config\config.yaml
) else (
    echo   ℹ config\config.yaml not found (already removed)
)

echo.
echo [2/5] Cleaning personal digest files...
if exist digest\digest_*.json (
    del digest\digest_*.json
    echo   ✓ Removed personal digest files
) else (
    echo   ℹ No personal digest files found
)

if exist digest\digest_*.md (
    del digest\digest_*.md
    echo   ✓ Removed personal digest markdown files
) else (
    echo   ℹ No personal digest markdown files found
)

echo.
echo [3/5] Cleaning logs...
if exist logs\*.log (
    del logs\*.log
    echo   ✓ Removed log files
) else (
    echo   ℹ No log files found
)

echo.
echo [4/5] Cleaning Python cache...
if exist src\backend\__pycache__ (
    rmdir /s /q src\backend\__pycache__
    echo   ✓ Removed Python cache
)

if exist tests\__pycache__ (
    rmdir /s /q tests\__pycache__
    echo   ✓ Removed test cache
)

echo.
echo [5/5] Cleaning frontend build files...
if exist src\frontend\dist (
    rmdir /s /q src\frontend\dist
    echo   ✓ Removed frontend build
)

if exist src\frontend\node_modules (
    echo   ℹ node_modules found (will be ignored by .gitignore)
)

echo.
echo ========================================
echo ✅ Project is ready for GitHub!
echo ========================================
echo.
echo Next steps:
echo 1. Review DEPLOYMENT_CHECKLIST.md
echo 2. git add .
echo 3. git commit -m "Initial commit"
echo 4. git push origin main
echo.
pause
