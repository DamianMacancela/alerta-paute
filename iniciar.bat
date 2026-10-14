@echo off
title Alerta Paute - Servidor Local
echo ==============================================
echo       INICIANDO SERVIDOR ALERTA PAUTE
echo ==============================================
echo Ciudadanos: http://localhost:8000
echo Panel Tecnico: http://localhost:8000/panel
echo.
call .\venv\Scripts\activate.bat
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
pause
