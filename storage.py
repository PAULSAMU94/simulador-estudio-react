"""
storage.py – Carga y guarda datos en archivos JSON.
"""

import json
import os

ARCHIVO_PREGUNTAS = "preguntas.json"
ARCHIVO_PROGRESO  = "progreso.json"


def cargar_preguntas() -> list[dict]:
    if not os.path.exists(ARCHIVO_PREGUNTAS):
        return []
    with open(ARCHIVO_PREGUNTAS, "r", encoding="utf-8") as f:
        return json.load(f)


def cargar_progreso() -> dict:
    if not os.path.exists(ARCHIVO_PROGRESO):
        return {}
    with open(ARCHIVO_PROGRESO, "r", encoding="utf-8") as f:
        return json.load(f)


def guardar_progreso(progreso: dict) -> None:
    with open(ARCHIVO_PROGRESO, "w", encoding="utf-8") as f:
        json.dump(progreso, f, ensure_ascii=False, indent=2)
