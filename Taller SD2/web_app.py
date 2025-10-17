import os
from concurrent import futures
from typing import Optional
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, PlainTextResponse
import grpc
import greeter_pb2 as pb2
import greeter_pb2_grpc as pb2_grpc

app = FastAPI(title="Greeter Web")

GRPC_TARGET = os.getenv("GRPC_TARGET", os.getenv("GRPC_URL", "localhost:50051"))

# Embedded gRPC server (optional)
grpc_server: Optional[grpc.Server] = None


@app.on_event("startup")
def start_embedded_grpc() -> None:
    """Start a local gRPC server inside the same container if enabled.

    Controlled by env vars:
      - EMBED_GRPC: '1'/true to enable (default), '0'/false to disable
      - GRPC_PORT: port to bind, default 50051
    """
    global grpc_server
    embed = os.getenv("EMBED_GRPC", "1").lower() not in {"0", "false", "no"}
    if not embed:
        return

    try:
        from server import Greeter  # reuse service implementation if available
    except Exception:
        # Fallback: minimal inline implementation
        class Greeter(pb2_grpc.GreeterServicer):
            def SayHello(self, request, context):
                return pb2.HelloReply(message=f"Hola, {request.name}! Bienvenido a gRPC con Protocol Buffers.")

    port = os.getenv("GRPC_PORT", "50051")
    bind_addr = f"0.0.0.0:{port}"
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    pb2_grpc.add_GreeterServicer_to_server(Greeter(), server)
    server.add_insecure_port(bind_addr)
    server.start()
    grpc_server = server


@app.on_event("shutdown")
def stop_embedded_grpc() -> None:
    global grpc_server
    if grpc_server is not None:
        grpc_server.stop(grace=None)
        grpc_server = None


def say_hello_via_grpc(name: str) -> str:
    with grpc.insecure_channel(GRPC_TARGET) as channel:
        stub = pb2_grpc.GreeterStub(channel)
        resp = stub.SayHello(pb2.HelloRequest(name=name or ""))
        return resp.message


@app.get("/health", response_class=PlainTextResponse)
def health() -> str:
    return "ok"


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return (
        """
        <!doctype html>
        <html>
          <head>
            <meta charset="utf-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1" />
            <title>Greeter Web</title>
            <style>
              body { font-family: system-ui, sans-serif; padding: 24px; max-width: 720px; margin: auto; }
              form { display: flex; gap: 8px; }
              input[type=text] { flex: 1; padding: 8px 10px; font-size: 16px; }
              button { padding: 8px 12px; font-size: 16px; cursor: pointer; }
              .hint { color: #666; margin-top: 8px; font-size: 14px; }
            </style>
          </head>
          <body>
            <h1>Greeter Web</h1>
            <p>Este sitio llama a un backend gRPC interno en Render.</p>
            <form action="/hello" method="get">
              <input type="text" name="name" placeholder="¿Cómo te llamas?" required />
              <button type="submit">Saludar</button>
            </form>
            <p class="hint">Backend gRPC: <code>""" + GRPC_TARGET + """</code></p>
          </body>
        </html>
        """
    )


@app.get("/hello", response_class=HTMLResponse)
def hello(name: str = Query("", min_length=0)) -> str:
    try:
        message = say_hello_via_grpc(name)
        return f"""
        <!doctype html>
        <html>
          <head>
            <meta charset=\"utf-8\" />
            <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
            <title>Saludo</title>
          </head>
          <body style=\"font-family: system-ui, sans-serif; padding: 24px; max-width: 720px; margin: auto;\"> 
            <p><strong>Respuesta del servidor:</strong> {message}</p>
            <p><a href=\"/\">Volver</a></p>
          </body>
        </html>
        """
    except Exception as e:
        return f"""
        <!doctype html>
        <html>
          <head><meta charset=\"utf-8\" /><title>Error</title></head>
          <body style=\"font-family: system-ui, sans-serif; padding: 24px; max-width: 720px; margin: auto;\">
            <h2>Error al llamar al backend gRPC</h2>
            <pre>{str(e)}</pre>
            <p>Destino: <code>{GRPC_TARGET}</code></p>
            <p><a href=\"/\">Volver</a></p>
          </body>
        </html>
        """
