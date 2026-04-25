@echo off
echo Iniciando FoodStore Backend...
call .venv\Scripts\activate
python -m uvicorn main:app --reload
pause
