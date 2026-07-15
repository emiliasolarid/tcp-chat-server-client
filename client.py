import socket
import sys
import threading 
import os
import select

# Receives messages from the server and handles file transfers.
def receive_messages(client_soc, username, stop_event):
    file_transfer = False   
    file_path = None
    file = None
    file_size = 0
    received_size = 0

    while not stop_event.is_set():
        try:
            # Check if the client socket is ready to read.
            ready_to_read, _, _ = select.select([client_soc], [], [], 5)
            if ready_to_read:
                message = client_soc.recv(1024)
                if not message or message == "You have left the server." or message.lower() == b'exit':
                    print("\nConnection closed by the server.")
                    stop_event.set()
                    break
                # Handle file transfer completion
                if file_transfer:
                    if message.endswith(b"ENDFILE"):
                        file.write(message[:-7])  
                        file.close()
                        file_transfer = False
                        sys.stdout.write("\r" + " " * 80 + "\r")
                        print(f"\nFile downloaded successfully to {file_path}. Size: {file_size} bytes.", end='', flush=True)
                        print("\nSend a message:", end='', flush=True)
                        continue
                    # Write file data to the file
                    file.write(message)
                    received_size += len(message)
                    print(f"\rDownloading... {received_size}/{file_size} bytes", end='', flush=True)
                    continue

                message = message.decode(errors='ignore')
                if message.startswith("STARTFILE"):
                    # Initialize file transfer
                    _, filename, file_size = message.split(" ", 2)
                    file_size = int(file_size)
                    file_path = os.path.join(username, filename)
                    os.makedirs(os.path.dirname(file_path), exist_ok=True)
                    file = open(file_path, 'wb')
                    file_transfer = True
                    received_size = 0
                    continue
                
                sys.stdout.write("\r" + " " * 80 + "\r")
                print(f"{message}")
                if not stop_event.is_set():
                    print("Send a message:", end='', flush=True)
        except Exception as e:
            if not stop_event.is_set():
                print(f"Error receiving message: {e}")
            break

# Sends a message to the server.
def send(message, client_soc):
    try:
        client_soc.sendall(message.encode())
    except Exception as e:
        print(f"Error sending message: {e}")

# Sends a download request to the server.
def download_file(client_soc, filename):
    send(f"download {filename}", client_soc)

# Handles user input and sends commands to the server.
def handle_user_commands(client_soc, stop_event):  
    while not stop_event.is_set():
        message = input("Send a message: ")
        if message.startswith("download"):
            parts = message.split(" ", 1)
            if len(parts) == 2:
                download_file(client_soc, parts[1])
            else:
                print("Invalid download command format. Use download <filename>.")
        elif message.startswith("@"):
            send(message, client_soc)
        elif message.lower() == "access":
            send("access", client_soc)
        elif message.lower() == "exit":
            send("exit", client_soc)
            stop_event.set()
            break
        else:
            send(message, client_soc)

# Starts the client, connects to the server, and initiates message handling.
def start_client(username, host, port):
    client_soc = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_soc.connect((host, port))
    except socket.error as e:
        print(f"Error connecting to server: {e}")
        return
    try:
        client_soc.sendall(username.encode())
    except socket.error as e:
        print(f"Error sending username: {e}")
        client_soc.close()
        return
    try:
        welcome_message = client_soc.recv(1024)
        print(welcome_message.decode())
    except socket.error as e:
        print(f"Error receiving welcome message: {e}")
        client_soc.close()
        return

    # Start a thread to receive messages from the server
    stop_event = threading.Event()
    receive_thread = threading.Thread(target=receive_messages, args=(client_soc, username, stop_event))
    receive_thread.daemon = True
    receive_thread.start()
    
    if not os.path.exists(username):
        os.makedirs(username)

    handle_user_commands(client_soc, stop_event)
    stop_event.set()
    receive_thread.join()
    client_soc.close()
    
if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python client.py <username> <host> <port>")
        exit(1)
    username = sys.argv[1]
    host = sys.argv[2]
    port = int(sys.argv[3])

    start_client(username,host,port)