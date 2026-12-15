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

## Puesta en marcha

```bash
cd Cortana_Server
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # editar y rellenar valores reales
python -m bridge.ws_server
```

El servidor queda escuchando en `ws://0.0.0.0:8765`.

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
