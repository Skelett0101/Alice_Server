import asyncio
import json
import os
import websockets
from dotenv import load_dotenv
from bridge.protocol import Paquete
from bridge.openclaw_adapter import consultar_openclaw

load_dotenv()
HOST = os.getenv("WS_HOST", "0.0.0.0")
PORT = int(os.getenv("WS_PORT", 8765))
TOKEN_SECRETO = os.getenv("TOKEN_CLIENTE")

async def manejar_cliente(websocket):
    print(f"[+] Cliente conectado desde {websocket.remote_address}")
    try:
        async for raw_msg in websocket:
            data = json.loads(raw_msg)
            paquete = Paquete(**data)

            if paquete.token != TOKEN_SECRETO:
                err = Paquete(tipo="error", datos={"texto": "Token inválido"})
                await websocket.send(err.model_dump_json())
                await websocket.close()
                return

            if paquete.tipo == "ping":
                pong = Paquete(id=paquete.id, tipo="pong", datos={"status": "ok"})
                await websocket.send(pong.model_dump_json())

            elif paquete.tipo == "mensaje_usuario":
                texto = paquete.datos.get("texto", "")
                resultado = await consultar_openclaw(texto)
                resp = Paquete(id=paquete.id, tipo="respuesta", datos=resultado)
                await websocket.send(resp.model_dump_json())

            elif paquete.tipo == "confirmacion":
                print(f"[SEGURIDAD] Confirmación recibida: {paquete.datos}")

    except websockets.exceptions.ConnectionClosed:
        print("[-] Cliente desconectado")

async def main():
    async with websockets.serve(manejar_cliente, HOST, PORT):
        print(f"[*] Servidor Cortana Bridge escuchando en ws://{HOST}:{PORT}")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
