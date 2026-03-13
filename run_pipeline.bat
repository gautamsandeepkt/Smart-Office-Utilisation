@echo off
echo -----------------------------------
echo Smart Office Image Processing Script (Windows)
echo -----------------------------------

:: Check for Python
python --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo Python is not installed or not added to PATH.
    echo Please install Python 3.9+ from https://www.python.org/downloads/
    pause
    exit /b
)

:: Install required Python packages
echo Installing required packages...
pip install --upgrade pip
pip install opencv-python numpy pandas scipy tqdm networkx ultralytics ipython

:: Check for process_images.py
if not exist process_images.py (
    echo Error: process_images.py not found.
    pause
    exit /b
)

:: Check for raw_images folder
if not exist raw_images (
    echo Error: raw_images folder not found.
    pause
    exit /b
)

:: Validate image files
set IMAGE_FOUND=0
for %%f in (jpg jpeg png) do (
    dir /b raw_images\*.%%f >nul 2>&1 && set IMAGE_FOUND=1
)

if %IMAGE_FOUND%==0 (
    echo No supported image files found in raw_images folder.
    pause
    exit /b
)

:: Create output folder if missing
if not exist output (
    mkdir output
)

:: Run script
echo Running process_images.py...
python process_images.py

echo Done. Output saved to /output.
pause