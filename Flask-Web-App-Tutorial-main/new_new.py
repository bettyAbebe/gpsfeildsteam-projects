import socket
import logging
import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('remote_sensor_data.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger()

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(('0.0.0.0', 9000))  # Listen on all interfaces
    server.listen(4)  # Support up to 4 connections
    logger.info("TCP server listening on port 9000...")

    while True:
        try:
            conn, addr = server.accept()
            logger.info(f"New connection from {addr}")
            while True:  # Keep connection open until client disconnects
                data = conn.recv(1460)
                if not data:  # Client closed connection
                    logger.info(f"Connection from {addr} closed")
                    break
                try:
                    decoded_data = data.decode('utf-8', errors='ignore')
                    if decoded_data:
                        timestamp = datetime.datetime.utcnow().strftime('%Y-%m-%d/%H-%M-%S')
                        logger.info(f"Received data from {addr}: {decoded_data}")
                        with open(f"remote_sensor_data_{timestamp}.txt", "a") as f:
                            f.write(f"{timestamp} | {addr} | {decoded_data}\n")
                    else:
                        logger.warning(f"Received empty or non-UTF-8 data from {addr}")
                except UnicodeDecodeError as e:
                    logger.error(f"Decoding error from {addr}: {e}. Data might be binary or base64.")
                except Exception as e:
                    logger.error(f"Error processing data from {addr}: {e}")
            conn.close()
        except socket.error as e:
            logger.error(f"Socket error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")

if __name__ == '__main__':
    main()
