@echo off
title Markdown Translator Pro
echo Dang khoi dong Markdown Translator Pro...

cd /d "C:\1_Code_Python\python-md-translator"
python main.py

if %errorlevel% neq 0 (
    echo.
    echo Da xay ra loi trong qua trinh chay ung dung.
    pause
)
