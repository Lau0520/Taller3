# Taller SD - Ejercicio 2: gRPC + Protocol Buffers (Greeter)

## Descripción
Este proyecto implementa un ejemplo de comunicación remota usando **gRPC** y **Protocol Buffers** en Python.  
El cliente envía su nombre al servidor, y este responde con un saludo generado remotamente.

---

##  Estructura del proyecto
```
TALLER SD2/
├── greeter.proto          # contrato (IDL) en formato Protocol Buffers
├── greeter_pb2.py         # generado automáticamente
├── greeter_pb2_grpc.py    # generado automáticamente
├── server.py              # implementación del servidor gRPC
└── client.py              # cliente que invoca el método remoto
```

---

## Paso 1 - Generar los archivos del protocolo (.proto → .py)
Desde la carpeta del proyecto donde está `greeter.proto` se ejecuta:

```bash
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. greeter.proto
```

Esto crea automáticamente los archivos `greeter_pb2.py` y `greeter_pb2_grpc.py`.

---

## Paso 2 - Ejecutar la aplicación en la misma máquina

### Terminal 1 — Servidor
```bash
python server.py
```
Salida:
```
 Servidor gRPC escuchando en :50051 ... (Ctrl+C para detener)
```

### Terminal 2 — Cliente
```bash
python client.py
```
```
¿Cómo te llamas? Laura
 Respuesta del servidor: ¡Hola, Laura! Bienvenido a gRPC con Protocol Buffers.
```

### PASOS CON NGROK

### Terminal 1 — servidor

```bash
python server.py
```
### terminal 2
primero en la terminal donde esta ngrok se coloca: 

```bash
ngrok tcp 50051
```
para poder abrir el puerto y se vera algo asi:
    Servidor gRPC escuchando en 0.0.0.0:50051

### terminal 3

```bash
python client.py 2.tcp.ngrok.io:18844
```
Lo que aparece:

Conectando a: 2.tcp.ngrok.io:18844
¿Cómo te llamas? Laura
Respuesta: Hola, Laura! Bienvenido a gRPC con Protocol Buffers


