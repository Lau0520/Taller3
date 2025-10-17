import grpc
from concurrent import futures
import greeter_pb2_grpc as pb2_grpc
import greeter_pb2 as pb2

class Greeter(pb2_grpc.GreeterServicer):
    def SayHello(self, request, context):
        return pb2.HelloReply(message=f"Hola, {request.name}! Bienvenido a gRPC con Protocol Buffers.")

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    pb2_grpc.add_GreeterServicer_to_server(Greeter(), server)
    # 👇 Escucha en todas las interfaces (para ngrok y red)
    server.add_insecure_port("0.0.0.0:50051")
    server.start()
    print("✅ Servidor gRPC escuchando en 0.0.0.0:50051")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
