@echo off
title Lets find you a Doctor👍 Launcher
echo ==================================================
echo       Lets find you a Doctor👍 Launcher
echo ==================================================
echo.
echo Starting the doctor suggestion backend...
echo (It will automatically manage Python & dependencies using uv)
echo.

:: Launch the Flask server in a separate terminal window
start "Lets find you a Doctor Backend" /min "C:\Users\pc204\.local\bin\uv" run --with flask --with pandas --with openpyxl python app.py

:: Wait for 3 seconds for the server to boot
echo Waiting for the server to start up...
timeout /t 3 /nobreak > nul

:: Open the application in the default web browser
echo.
echo Launching your default browser...
start http://127.0.0.1:5000

echo.
echo Application is running at http://127.0.0.1:5000
echo.
echo NOTE: Please keep this command prompt open to keep the backend server running.
echo To stop the server, you can close this window or the background backend window.
echo.
pause
