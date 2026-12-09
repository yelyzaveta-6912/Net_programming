import socket

HOST = "127.0.0.1"
PORT = 5000
BUFFER_SIZE = 4096

filename = input("Enter filename: ")

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.connect((HOST, PORT))

    with open(filename, "rb") as file:
        while True:
            data = file.read(BUFFER_SIZE)

            if not data:
                break

            client.sendall(data)

    print("File sent successfully.")
