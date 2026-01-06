import hashlib
import socket
import sys


BUFFER_SIZE = 4096


def receive_file(bind_ip, bind_port, output_path):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((bind_ip, bind_port))
    server_socket.listen(1)

    try:
        connection, _ = server_socket.accept()
        file_hasher = hashlib.md5()
        with connection:
            with open(output_path, "wb") as output_file:
                while True:
                    data = connection.recv(BUFFER_SIZE)
                    if not data:
                        break
                    output_file.write(data)
                    file_hasher.update(data)
        return file_hasher.hexdigest()
    finally:
        server_socket.close()


def request_checksum(checksum_ip, checksum_port, file_id):
    message = f"KI|{file_id}"
    with socket.create_connection((checksum_ip, checksum_port)) as checksum_connection:
        checksum_connection.sendall(message.encode("utf-8"))
        checksum_connection.shutdown(socket.SHUT_WR)
        response_bytes = b""
        while True:
            data = checksum_connection.recv(BUFFER_SIZE)
            if not data:
                break
            response_bytes += data
    response_text = response_bytes.decode("utf-8", errors="ignore").strip()
    if not response_text:
        return ""
    parts = response_text.split("|", 1)
    if len(parts) != 2:
        return ""
    length_text, checksum_value = parts
    try:
        expected_length = int(length_text)
    except ValueError:
        return ""
    if expected_length == 0:
        return ""
    return checksum_value


def main():
    if len(sys.argv) != 7:
        print(
            "Usage: python3 netcopy_srv.py <srv_ip> <srv_port> <chsum_ip> <chsum_port> <file_id> <filename>"
        )
        sys.exit(1)

    bind_ip = sys.argv[1]
    checksum_server_ip = sys.argv[3]
    file_identifier = sys.argv[5]
    output_path = sys.argv[6]

    try:
        bind_port = int(sys.argv[2])
        checksum_server_port = int(sys.argv[4])
    except ValueError:
        print("Ports must be integers")
        sys.exit(1)

    received_checksum = receive_file(bind_ip, bind_port, output_path)
    expected_checksum = request_checksum(
        checksum_server_ip, checksum_server_port, file_identifier
    )

    if received_checksum and expected_checksum and received_checksum == expected_checksum:
        print("Csum ok")
    else:
        print("Csum failed")


if __name__ == "__main__":
    main()