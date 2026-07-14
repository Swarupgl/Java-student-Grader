@echo off
echo =============================================
echo  Building OOP Grader for Windows 11
echo =============================================
echo.

REM Use python.exe explicitly to ensure correct environment
set PYTHON=python.exe

REM Install PyInstaller
echo [1/3] Installing PyInstaller...
%PYTHON% -m pip install pyinstaller --quiet
if %ERRORLEVEL% NEq 0 (
    echo ERROR: Could not install PyInstaller.
    echo Make sure Python is installed and in PATH.
    pause
    exit /b 1
)

REM Auto-detect customtkinter path
echo [2/3] Finding customtkinter...
for /f "delims=" %%i in ('%PYTHON% -c "import customtkinter, os; print(os.path.dirname(customtkinter.__file__))"') do set CTK_PATH=%%i
if "%CTK_PATH%"=="" (
    echo ERROR: customtkinter not found. Run: python -m pip install customtkinter
    pause
    exit /b 1
)
echo Found at: %CTK_PATH%

REM Build the app
echo [3/3] Building executable...
%PYTHON% -m PyInstaller ^
  --noconfirm ^
  --clean ^
  --name "OOP Grader" ^
  --windowed ^
  --add-data "%CTK_PATH%;customtkinter" ^
  --hidden-import customtkinter ^
  --hidden-import PIL ^
  --hidden-import PIL._tkinter_finder ^
  --collect-all customtkinter ^
  main.py

echo.
if exist "dist\OOP Grader\OOP Grader.exe" (
    echo =============================================
    echo  SUCCESS!
    echo  Your app is at:
    echo  dist\OOP Grader\OOP Grader.exe
    echo.
    echo  ZIP and share the entire "dist\OOP Grader\"
    echo  folder with your friend.
    echo  They do NOT need Python installed.
    echo =============================================
    start "" "dist\OOP Grader"
) else (
    echo =============================================
    echo  Build failed. See output above for errors.
    echo =============================================
)
pause
