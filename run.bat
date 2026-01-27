@echo off
echo Starting Discord URL Sender...
call "%USERPROFILE%\anaconda3\Scripts\activate.bat" discord_url_sender
cd src
python main.py
pause
