import socket

HOST = "127.0.0.1"
PORT = 5000
BUFFER_SIZE = 4096

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind((HOST, PORT))
    server.listen()

    print(f"Server is listening on {HOST}:{PORT}")

    conn, addr = server.accept()

    with conn:
        print(f"Connected by {addr}")

        with open("received.txt", "wb") as file:
            while True:
                data = conn.recv(BUFFER_SIZE)

                if not data:
                    break

                file.write(data)

        print("File received and saved successfully.")
