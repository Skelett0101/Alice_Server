import os
import aiohttp
from dotenv import load_dotenv

load_dotenv()

async def consultar_openclaw(texto_usuario: str) -> dict:
    openclaw_url = os.getenv("OPENCLAW_GATEWAY_URL", "http://127.0.0.1:18789/v1/chat/completions")
    openclaw_token = os.getenv("OPENCLAW_GATEWAY_TOKEN", "").strip()

    headers = {"Content-Type": "application/json"}
    if openclaw_token:
        headers["Authorization"] = f"Bearer {openclaw_token}"

    payload = {
        "model": "openclaw",
        "user": "cris_clin",
        "messages": [{"role": "user", "content": texto_usuario}]
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(openclaw_url, json=payload, headers=headers, timeout=45) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    respuesta = data["choices"][0]["message"]["content"]
                    return {"texto": respuesta, "emocion": "neutral"}
                detalle = await resp.text()
                return {"texto": f"Error OpenClaw HTTP {resp.status}: {detalle}", "emocion": "alerta"}
    except Exception as e:
        return {"texto": f"Fallo conectando con OpenClaw: {str(e)}", "emocion": "error"}
