@echo off
title Torre Edmon - Visor Maestro Unificado (16 Capas)
start "" http://127.0.0.1:4177/visor/
node "%~dp0tools\servir_visor.mjs" 4177
