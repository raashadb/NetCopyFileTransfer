import hashlib
import os
import socket
import sys


BUFFER_SIZE = 4096


def send_file(server_ip, server_port, file_path):
    file_hasher = hashlib.md5()

    with socket.create_connection((server_ip, server_port)) as connection:
        with open(file_path, "rb") as file_to_send:
            while True:
                file_chunk = file_to_send.read(BUFFER_SIZE)
                if not file_chunk:
                    break
                connection.sendall(file_chunk)
                file_hasher.update(file_chunk)

    return file_hasher.hexdigest()


def upload_checksum(checksum_ip, checksum_port, file_id, checksum_value):
    checksum_length = len(checksum_value)
    message = f"BE|{file_id}|60|{checksum_length}|{checksum_value}"

    with socket.create_connection((checksum_ip, checksum_port)) as checksum_connection:
        checksum_connection.sendall(message.encode("utf-8"))
        checksum_connection.shutdown(socket.SHUT_WR)
        while checksum_connection.recv(BUFFER_SIZE):
            pass


def main():
    if len(sys.argv) != 7:
        print(
            "Usage: python3 netcopy_cli.py <srv_ip> <srv_port> <chsum_ip> <chsum_port> <file_id> <filename>"
        )
        sys.exit(1)

    server_ip = sys.argv[1]
    checksum_server_ip = sys.argv[3]
    file_identifier = sys.argv[5]
    file_path = sys.argv[6]

    try:
        server_port = int(sys.argv[2])
        checksum_server_port = int(sys.argv[4])
    except ValueError:
        print("Ports needto be integers")
        sys.exit(1)

    if not os.path.isfile(file_path):
        print(f"File not found: {file_path}")
        sys.exit(1)

    checksum_value = send_file(server_ip, server_port, file_path)
    upload_checksum(checksum_server_ip, checksum_server_port, file_identifier, checksum_value)


if __name__ == "__main__":
    main()
