import socket
import sys
import threading
import time


def handle_client(connection, address, storage, storage_lock):
    try:
        received_bytes = b""
        while True:
            data = connection.recv(4096)
            if not data:
                break
            received_bytes += data
        if not received_bytes:
            return
        message = received_bytes.decode("utf-8", errors="ignore").strip()
        if message.startswith("BE|"):
            parts = message.split("|")
            if len(parts) != 5:
                connection.sendall(b"ERR")
                return
            _, file_id_str, validity_str, length_str, checksum_value = parts
            try:
                file_id = int(file_id_str)
                validity_seconds = int(validity_str)
                checksum_length = int(length_str)
            except ValueError:
                connection.sendall(b"ERR")
                return
            expiry_time = time.time() + validity_seconds
            with storage_lock:
                storage[file_id] = {
                    "checksum": checksum_value,
                    "length": checksum_length,
                    "expires": expiry_time,
                }
            connection.sendall(b"OK")
        elif message.startswith("KI|"):
            parts = message.split("|")
            if len(parts) != 2:
                connection.sendall(b"0|")
                return
            _, file_id_str = parts
            try:
                file_id = int(file_id_str)
            except ValueError:
                connection.sendall(b"0|")
                return
            with storage_lock:
                stored = storage.get(file_id)
                if stored is None:
                    connection.sendall(b"0|")
                    return
                if stored["expires"] < time.time():
                    del storage[file_id]
                    connection.sendall(b"0|")
                    return
                response_text = f"{stored['length']}|{stored['checksum']}"
            connection.sendall(response_text.encode("utf-8"))
        else:
            connection.sendall(b"ERR")
    finally:
        connection.close()


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 checksum_srv.py <ip> <port>")
        sys.exit(1)

    bind_ip = sys.argv[1]
    try:
        bind_port = int(sys.argv[2])
    except ValueError:
        print("Port must be an integer")
        sys.exit(1)

    storage = {}
    storage_lock = threading.Lock()

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((bind_ip, bind_port))
    server_socket.listen()

    try:
        while True:
            client_connection, client_address = server_socket.accept()
            client_thread = threading.Thread(
                target=handle_client,
                args=(client_connection, client_address, storage, storage_lock),
                daemon=True,
            )
            client_thread.start()
    finally:
        server_socket.close()


if __name__ == "__main__":
    main()