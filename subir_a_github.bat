@echo off
title Subir Alerta Paute a GitHub
echo ========================================================
echo         SUBIENDO PROYECTO ALERTA PAUTE A GITHUB
echo ========================================================
echo Usuario: DamianMacancela
echo Repositorio: https://github.com/DamianMacancela/alerta-paute
echo.
git branch -M main
git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ========================================================
    echo  [EXITO] El proyecto se subio correctamente a tu GitHub!
    echo  Enlace: https://github.com/DamianMacancela/alerta-paute
    echo ========================================================
) else (
    echo.
    echo ========================================================
    echo  [NOTA] Si el repositorio todavia no existe en tu cuenta:
    echo  1. Entra a https://github.com/new
    echo  2. En Repository name escribe: alerta-paute
    echo  3. Haz clic en "Create repository" (sin agregar README)
    echo  4. Vuelve a ejecutar este archivo subir_a_github.bat
    echo ========================================================
)
echo.
pause
