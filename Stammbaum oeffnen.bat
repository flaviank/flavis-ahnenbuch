@echo off
rem Doppelklick: Stammbaum neu erzeugen und im Browser oeffnen, ohne eigene Daten die Beispielfamilie
set PYTHONUTF8=1
cd /d "%~dp0"
py -3 ansicht\bauen.py --oeffnen || pause
