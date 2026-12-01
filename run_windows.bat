@echo off
title MoodLens 2.0
py -m pip install -r requirements.txt
py -m streamlit run app.py
pause
