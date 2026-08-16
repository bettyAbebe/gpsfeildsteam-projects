import socket

HOST = '0.0.0.0'  # Listen on all interfaces
PORT = 3214       # Your target port

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind((HOST, PORT))
    server.listen()
    print(f"[+] Listening on {HOST}:{PORT}")
    
    while True:
        conn, addr = server.accept()
        print(f"[+] Connection from {addr}")
        with conn:
            while True:
                data = conn.recv(1024)
                if not data:
                    break
                print(f"[DATA FROM GATEWAY] {data.decode(errors='ignore')}")