import socket
import threading
import sys 
from sys import argv
import os

clients = {}
lock = threading.Lock()

# Sends a message to all connected clients except the excluded client.
def broadcast(message, exclude_client=None):
    with lock:
        for client in list(clients.keys()):
            if client != exclude_client:
                try:
                    client.sendall(message.encode())
                except Exception as e:
                    print(f"Error broadcasting message: {e}")
                    client.close()
                    del clients[client]

# Sends a message to a specific user. Others can't see this message.
def unicast(message, target_user, sender_soc):
    with lock:
        for client, username in clients.items():
            if username == target_user:
                try:
                    client.sendall(message.encode()) 
                except Exception as e:
                    print(f"Error sending unicast message: {e}")
                    client.close()
                    del clients[client]
                return
        error_msg = f"User {target_user} not found."    
        try:
            sender_soc.sendall(error_msg.encode())
        except Exception as e:
            print(f"Error sending error message: {e}")
            sender_soc.close()
            del clients[sender_soc]

# Receives messages from a client and handles different commands.
def receive_messages(client_soc, username):
    try: 
        while True:
            data = client_soc.recv(1024)
            if not data:
                break
            message = data.decode()
            if message.startswith("download"):
                handle_download_command(client_soc, message.split(" ", 1)[1])    
            elif message.startswith("@"):
                if " " in message:
                    target_user, msg = message[1:].split(" ", 1)
                    unicast(f"{username}: {msg}", target_user, client_soc)
                else:
                    error_msg = "Invalid unicast message format. Use @username message."
                    client_soc.sendall(error_msg.encode())
            elif message.lower() == "access":
                handle_access(client_soc)
            elif message.lower() == "exit":
                handle_exit(client_soc, username)
                break
            else:
                broadcast(f"{username}: {message}", exclude_client=client_soc)
    except Exception as e:
        print(f"Error handling client message: {e}")
    finally:
        with lock:
            if client_soc in clients:
                del clients[client_soc]
        client_soc.close()

# Handles a file download request from a client.
def handle_download_command(client_soc, filename):
    shared_files_path = os.getenv('SERVER_SHARED_FILES', 'SharedFiles')
    file_path = os.path.join(shared_files_path, filename)
    
    if os.path.exists(file_path) and os.path.isfile(file_path):
        try:
            file_size = os.path.getsize(file_path)
            client_soc.sendall(f"STARTFILE {filename} {file_size}".encode())  
            with open(file_path, 'rb') as file:
                while chunk := file.read(1024):
                    client_soc.sendall(chunk)
            client_soc.sendall(b"ENDFILE")  
        except Exception as e:
                print(f"Error sending file: {e}")
                client_soc.close()
                with lock:
                    if client_soc in clients:
                        del clients[client_soc]
    else:
        try:
            client_soc.sendall(f"File {filename} not found.".encode())
        except Exception as e:
            print(f"Error sending error message: {e}")
        finally:
            client_soc.close()
            with lock:
                if client_soc in clients:
                    del clients[client_soc]

# Handles an access request to list shared files.
def handle_access(client_soc):
    shared_files_path = os.getenv('SERVER_SHARED_FILES', 'SharedFiles')

    if os.path.exists(shared_files_path) and os.path.isdir(shared_files_path):
        files = [f for f in os.listdir(shared_files_path) if not f.startswith('.')]
        access_message = f"Access successful. Number of files in the folder: {len(files)}\nFiles:\n" + "\n".join(files)
    else:
        access_message = "Shared files folder not found."
    try:
        client_soc.sendall(access_message.encode())
    except Exception as e:
        print(f"Error sending access message: {e}")
        client_soc.close()
        with lock:
            if client_soc in clients:
                del clients[client_soc]

# Handles a client's exit request.
def handle_exit(client_soc, username):
    print(f"\nUser {username} connection closed.")
    broadcast(f"{username} has left the chat", exclude_client=client_soc)
    try:
        client_soc.sendall("You have left the server.".encode())
    except Exception as e:
        print(f"Error sending exit message: {e}")
    with lock:
        if client_soc in clients:
            del clients[client_soc]
    client_soc.close()

# Handles multiple client connections.
def handle_client(client_soc, client_addr):
    try:
        username = client_soc.recv(1024).decode()
        if not username:
            client_soc.sendall("Invalid username. Connection closed.".encode())
            client_soc.close()
            return
        if username in clients.values():
            client_soc.sendall("Username already in use. Connection closed.".encode())
            client_soc.close()
            return
    except socket.error as e:
        print(f"Error receiving username: {e}")
        client_soc.close()
        return
    
    with lock:
        clients[client_soc] = username
    print(f"\nNew connection from user {username}:{client_addr}")
    broadcast(f"{username} has joined the chat", exclude_client=client_soc)
    
    welcome_msg = "Welcome to the server!\n"
    with lock:
        online_clients = [name for sock, name in clients.items() if sock != client_soc]
        welcome_msg += "Online clients: " + ", ".join(online_clients) if online_clients else "No other clients online."
    try:
        client_soc.sendall(welcome_msg.encode())
    except Exception as e:
        print(f"Error sending welcome message: {e}")
        client_soc.close()
        with lock:
            if client_soc in clients:
                del clients[client_soc]
    receive_messages(client_soc, username)

# Starts the server and listens for incoming connections.                   
def start_server(port):
    server_soc = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_soc.bind(('localhost',port))
    server_soc.listen(7)
    print(f"The server is ready to receive on port {port}")

    try:
        while True:
            client_soc,client_addr = server_soc.accept()
            print(f"Connection from {client_addr}")
            client_handler = threading.Thread(target=handle_client,args=(client_soc,client_addr))
            client_handler.start()
    except KeyboardInterrupt:
        print("Server shutting down.")
        with lock:
            server_soc.close()
            for client_soc in clients:
                client_soc.close()
            exit(0)
         
if __name__=="__main__":
    if len(argv) != 2:
        print("Usage: python server.py <port>")
        exit(1)
    port = int(sys.argv[1])
    start_server(port)