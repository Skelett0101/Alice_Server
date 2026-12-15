# Cortana_Server

Backend/bridge de **Cortana**: un servidor WebSocket que recibe mensajes del cliente y los reenvia al gateway de **OpenClaw** mediante su API compatible con OpenAI (`/v1/chat/completions`).

## Estructura

```
Cortana_Server/
├── bridge/
│   ├── local_api.py                              # (placeholder) API local
│   ├── openclaw_adapter.py                       # Adaptador HTTP hacia OpenClaw
│   ├── openclaw_adapter.py.bak.20261118-011738   # Backup del adaptador
│   ├── protocol.py                               # Modelo de paquetes (Pydantic)
│   └── ws_server.py                              # Servidor WebSocket principal
├── logs/
│   └── README.md                                 # Notas del directorio de logs
├── openclaw_skills/
│   └── control_window/
│       └── SKILL.md                              # (placeholder) Skill de OpenClaw
├── .env.example                                  # Plantilla de variables de entorno
├── .gitignore
└── README.md
```

## Que hace cada archivo

| Archivo | Descripcion |
|---|---|
| `bridge/ws_server.py` | Servidor WebSocket (`ws://HOST:PORT`). Valida el token del cliente, responde `ping` con `pong` y reenvia los `mensaje_usuario` a OpenClaw. |
| `bridge/openclaw_adapter.py` | Funcion `consultar_openclaw(texto)`: hace `POST` a `OPENCLAW_GATEWAY_URL` con `Authorization: Bearer <token>`, `model: "openclaw"` y `user: "cris_clin"` (hilo estable). Devuelve `{texto, emocion}`. |
| `bridge/protocol.py` | Modelo `Paquete` (Pydantic): `id`, `tipo`, `token`, `datos`. |
| `bridge/local_api.py` | Placeholder para la API local del orquestador (sin implementar). |
| `bridge/openclaw_adapter.py.bak.20261118-011738` | Copia de seguridad de una version anterior del adaptador. |
| `logs/README.md` | Documenta el directorio de logs. |
| `openclaw_skills/control_window/SKILL.md` | Placeholder de skill de OpenClaw. |
| `.env.example` | Plantilla de variables de entorno (sin secretos reales). |
| `.gitignore` | Excluye `venv/`, `__pycache__/`, `.env` y logs. |
| `requirements.txt` | Dependencias Python del proyecto. |

## Variables de entorno

| Variable | Uso |
|---|---|
| `WS_HOST` | Host del WebSocket (default `0.0.0.0`) |
| `WS_PORT` | Puerto del WebSocket (default `8765`) |
| `TOKEN_CLIENTE` | Token que deben enviar los clientes en el campo `token` |
| `OPENCLAW_GATEWAY_URL` | URL del endpoint de chat de OpenClaw |
| `OPENCLAW_GATEWAY_TOKEN` | Token del gateway de OpenClaw |

## Inicializacion del proyecto (paso a paso)

### 1. Clonar e instalar dependencias

```bash
git clone git@github.com:Skelett0101/Alice_Server.git
cd Alice_Server
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configurar las variables de entorno

```bash
cp .env.example .env
# Editar .env y rellenar los valores reales:
#   TOKEN_CLIENTE, OPENCLAW_GATEWAY_URL, OPENCLAW_GATEWAY_TOKEN
```

> `.env` esta en `.gitignore`: nunca se sube al repo.

### 3. Ejecutar el servidor

```bash
python3 -m bridge.ws_server
```

El servidor queda escuchando en `ws://0.0.0.0:8765`.

## Archivo que se ejecuta

El punto de entrada del proyecto es **`bridge/ws_server.py`**, invocado como
modulo desde la raiz del proyecto:

```bash
python3 -m bridge.ws_server
```

- Levanta el servidor WebSocket en `ws://HOST:PORT` (default `0.0.0.0:8765`),
  valida el `token` de cada `Paquete` contra `TOKEN_CLIENTE` y despacha los
  mensajes `ping`, `mensaje_usuario` y `confirmacion`.
- Debe ejecutarse como **modulo** (`-m`) desde la raiz, no como
  `python3 bridge/ws_server.py`, porque los imports son `from bridge.xxx`.
- `bridge/openclaw_adapter.py` **no se ejecuta solo**: lo usa `ws_server.py`
  para reenviar cada `mensaje_usuario` al gateway de OpenClaw.

### Nota: ejecucion sin venv

Si instalas las dependencias en tu usuario:

```bash
python3 -m pip install --user --break-system-packages aiohttp websockets pydantic python-dotenv
python3 -m bridge.ws_server
```

## Protocolo

Los mensajes son JSON con el formato de `Paquete`:

```json
{
  "id": "uuid",
  "tipo": "mensaje_usuario",
  "token": "<TOKEN_CLIENTE>",
  "datos": { "texto": "Hola" }
}
```

Tipos soportados: `ping`, `mensaje_usuario`, `confirmacion`, `respuesta`, `pong`, `error`.
