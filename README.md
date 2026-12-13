# mako_ai

<div align="center">

![mako_ai](docs/present.png)

**Asistente de código local con Ollama** — Una sola ventana de escritorio, IA 100% offline.

`Python` · `Flask` · `Ollama` · `pywebview`

</div>

---

## Arquitectura

```
mako_ai/
├── run.py                    # Punto de entrada: abre UNA ventana (pywebview) "mako_ai"
├── config.json               # Configuración (Ollama, modelo, ventana, servidor, IA)
├── requirements.txt          # Dependencias Python
├── mako/                     # Backend Python
│   ├── __init__.py
│   ├── config.py             # Lee config.json
│   ├── ollama.py             # Gestión de Ollama (servidor, modelos, generación)
│   └── server.py             # Flask: rutas / , /chat , /execute
├── frontend/                 # Interfaz web (servida por Flask)
│   ├── index.html            # Estructura del chat
│   ├── style.css             # Estilos
│   └── app.js                # Chat, voz, copiar/guardar/ejecutar código
└── launchers/                # Lanzadores alternativos
    ├── node/launcher.js      # Node.js: arranca el backend y abre la interfaz
    └── rust/                 # Rust: binario nativo (cargo build --release)
        ├── Cargo.toml
        └── src/main.rs
```

## Uso

```bash
pip install -r requirements.txt
python run.py
```

Abre **una sola ventana** con la interfaz (pywebview). Si pywebview no está
disponible, abre la interfaz en el navegador por defecto.

## Alternativas de arranque

```bash
# Con Node.js
node launchers/node/launcher.js

# Con Rust (binario nativo)
cd launchers/rust && cargo build --release
./target/release/mako_ai
```

## Configuración

Edita `config.json`:

| Clave | Descripción |
|---|---|
| `ollama_url` | URL del servidor Ollama |
| `modelo` | Modelo principal (default: llama3.1:8b) |
| `modelo_alternativo` | Respaldo ligero (deepseek-coder:1.5b) |
| `ventana.titulo` | Título de la ventana (mako_ai) |
| `ventana.ancho / alto` | Tamaño de la ventana |
| `servidor.puerto` | Puerto del backend Flask |

## Requisitos

- Python 3.9+
- Ollama instalado ([ollama.com/download](https://ollama.com/download))
