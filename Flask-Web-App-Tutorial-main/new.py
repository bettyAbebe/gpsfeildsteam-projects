import socket

HOST = '0.0.0.0'  # Listen on all interfaces
PORT = 9000       # Choose any port not in use

# Set up the server socket
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
    # Allow port reuse to avoid "Address already in use" errors
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen()
    
    print(f"🚀 Listening on port {PORT}...")

    while True:  # Keep the server running to accept multiple connections
        try:
            conn, addr = server_socket.accept()
            print(f"📡 Connected by {addr}")
            with conn:
                while True:
                    try:
                        data = conn.recv(1024)
                        if not data:  # Client closed the connection gracefully
                            print(f"📴 Client {addr} disconnected")
                            break
                        print(f"📥 Received: {data}")  # Raw bytes
                        print(type(data))
                        print(f"📥 Received (hex): {data.hex()}")  # Hex representation
                        print(type(data.hex()))
                        # Optionally send a response back to the client
                        conn.sendall(b"Message received!")  # Example response
                    except ConnectionResetError:
                        print(f"❌ Connection forcibly closed by {addr}")
                        break
                    except ConnectionAbortedError:
                        print(f"❌ Connection aborted by {addr}")
                        break
                    except socket.error as e:
                        print(f"❌ Socket error with {addr}: {e}")
                        break
        except KeyboardInterrupt:
            print("\n🛑 Server shutting down...")
            break
        except socket.error as e:
            print(f"❌ Server socket error: {e}")
            break


        