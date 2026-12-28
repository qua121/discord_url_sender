@echo off
echo Starting Discord URL Sender...
if exist "%USERPROFILE%\anaconda3\Scripts\activate.bat" (
    call "%USERPROFILE%\anaconda3\Scripts\activate.bat" discord_url_sender
) else if exist "%USERPROFILE%\miniconda3\Scripts\activate.bat" (
    call "%USERPROFILE%\miniconda3\Scripts\activate.bat" discord_url_sender
) else (
    echo Anaconda or Miniconda was not found in "%USERPROFILE%".
    echo To start without them, run: python src\main.py
    pause
    exit /b 1
)
if errorlevel 1 if /i not "%CONDA_DEFAULT_ENV%"=="discord_url_sender" (
    echo Could not activate the conda environment "discord_url_sender".
    echo See README.md to create it.
    pause
    exit /b 1
)
cd /d "%~dp0src"
python main.py
pause
