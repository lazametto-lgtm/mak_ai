"""Configuración central de mako_ai: carga config.json."""
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

with open(os.path.join(BASE_DIR, "config.json"), encoding="utf-8") as f:
    CFG = json.load(f)

OLLAMA_URL = CFG["ollama_url"].rstrip("/")
MODELO_DEFAULT = CFG["modelo"]
MODELO_ALTERNATIVO = CFG["modelo_alternativo"]
TITULO = CFG["ventana"]["titulo"]
ANCHO = CFG["ventana"]["ancho"]
ALTO = CFG["ventana"]["alto"]
HOST = CFG["servidor"]["host"]
PUERTO = CFG["servidor"]["puerto"]
IA_OPCIONES = CFG["ia"]
