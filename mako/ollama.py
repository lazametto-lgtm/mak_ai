"""Gestión de Ollama: detectar servidor, iniciar proceso, descargar modelo, chatear."""
import os
import shutil
import socket
import subprocess
import sys
import time

import requests

from . import config

PROCESO_OLLAMA = None


def _log(msg):
    print(msg)


def puerto_abierto(port, host="localhost"):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        ok = s.connect_ex((host, port)) == 0
        s.close()
        return ok
    except OSError:
        return False


def _puerto():
    from urllib.parse import urlparse
    p = urlparse(config.OLLAMA_URL)
    return p.port or (443 if p.scheme == "https" else 11434)


def _host():
    from urllib.parse import urlparse
    return urlparse(config.OLLAMA_URL).hostname or "localhost"


def buscar_ejecutable():
    rutas = [
        shutil.which("ollama"),
        r"C:\Program Files\Ollama\ollama.exe",
        os.path.expandvars(r"C:\Users\%USERNAME%\AppData\Local\Programs\Ollama\ollama.exe"),
        "/usr/local/bin/ollama",
        "/usr/bin/ollama",
    ]
    for ruta in filter(None, rutas):
        if os.path.isfile(ruta) or ruta == "ollama":
            return ruta
    return None


def modelo_instalado(modelo):
    try:
        r = requests.get(f"{config.OLLAMA_URL}/api/tags", timeout=5)
        if r.status_code == 200:
            return any(modelo in m["name"] for m in r.json().get("models", []))
    except (requests.RequestException, ValueError, KeyError):
        pass
    return False


def descargar_modelo(modelo):
    _log(f"[mako_ai] Descargando modelo {modelo} (puede tardar)...")
    try:
        r = requests.post(f"{config.OLLAMA_URL}/api/pull",
                          json={"name": modelo, "stream": False}, timeout=600)
        if r.status_code == 200:
            _log(f"[mako_ai] Modelo {modelo} listo")
            return True
    except requests.RequestException as e:
        _log(f"[mako_ai] Error descargando {modelo}: {e}")
    return False


def iniciar_servidor():
    """Inicia 'ollama serve' si no está corriendo. Devuelve True/False."""
    global PROCESO_OLLAMA
    if puerto_abierto(_puerto(), _host()):
        _log("[mako_ai] Ollama ya está corriendo")
        return True

    exe = buscar_ejecutable()
    if not exe:
        _log("[mako_ai] Ollama no encontrado. Instala: https://ollama.com/download")
        return False

    kwargs = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if sys.platform == "win32":
        kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW

    try:
        PROCESO_OLLAMA = subprocess.Popen([exe, "serve"], **kwargs)
    except OSError as e:
        _log(f"[mako_ai] No se pudo iniciar Ollama: {e}")
        return False

    for _ in range(30):
        time.sleep(1)
        if puerto_abierto(_puerto(), _host()):
            _log("[mako_ai] Servidor Ollama iniciado")
            return True
    _log("[mako_ai] Timeout esperando a Ollama")
    return False


def detener_servidor():
    global PROCESO_OLLAMA
    if PROCESO_OLLAMA:
        try:
            PROCESO_OLLAMA.terminate()
            PROCESO_OLLAMA.wait(timeout=5)
        except subprocess.TimeoutExpired:
            PROCESO_OLLAMA.kill()
        PROCESO_OLLAMA = None
        _log("[mako_ai] Servidor Ollama detenido")


def inicializar():
    """Servidor + modelo activo. Devuelve el nombre del modelo o None."""
    if not iniciar_servidor():
        return None

    modelo = config.MODELO_DEFAULT
    if not modelo_instalado(modelo):
        _log(f"[mako_ai] Modelo {modelo} no instalado")
        if not descargar_modelo(modelo):
            modelo = config.MODELO_ALTERNATIVO
            if not descargar_modelo(modelo):
                return None
    return modelo


def generar(modelo, mensaje, sistema):
    """Llama a la API de Ollama y devuelve la respuesta como texto."""
    prompt = f"{sistema}\n\nUsuario: {mensaje}\nmako_ai:"
    r = requests.post(
        f"{config.OLLAMA_URL}/api/generate",
        json={
            "model": modelo,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": config.IA_OPCIONES.get("temperature", 0.7),
                "num_predict": config.IA_OPCIONES.get("num_predict", 2048),
            },
        },
        timeout=120,
    )
    r.raise_for_status()
    return r.json().get("response", "").strip() or "Sin respuesta"
