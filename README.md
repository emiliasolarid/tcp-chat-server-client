# Chat Server and Client

This project implements a basic chat server and client with additional functionalities such as file download and access to shared files.

## Features

- **Server (`server.py`)**:
  - Starts a server that listens for incoming connections.
  - Handles multiple clients using threads.
  - Supports broadcasting messages to all clients.
  - Supports unicast messages to specific clients.
  - Allows clients to download files from a shared directory.
  - Allows clients to access a list of shared files.
  - Handles client disconnections gracefully.

- **Client (`client.py`)**:
  - Connects to the server.
  - Sends the username to the server.
  - Receives and displays messages from the server.
  - Supports sending messages to the server.
  - Supports downloading files from the server.
  - Supports accessing a list of shared files.
  - Handles disconnections gracefully.

## Requirements

- Python 3.x

## Usage

### Server

1. Navigate to the directory containing `server.py`.
2. Run the server with the following command:
```sh
    python3 server.py <port> 
```
    Replace `<port>` with the port number you want the server to listen on

### Client
1. Navigate to the directory containing [client.py](http://_vscodecontentref_/0).
2. Run the client with the following command:

```sh
    python3 client.py <username> <host> <port>
```
   Replace `<username>` with your desired username, `<host>` with the server's hostname or IP address, and `<port>` with the port number the server is listening on.

### Commands
- **Send a message**: Type your message and press Enter (broadcasts to all).
- **Send a unicast message**: Prefix the message with `@[username]` to send a direct message to a specific client. Example: `@john Hello, John!`
- **List shared files**: Type `access` and press Enter.
- **Download a file**: Type `download <filename>` and press Enter. Example: `download example.txt`
- **Exit the chat**: Type [exit](http://_vscodecontentref_/1) and press Enter.

# Additional Notes
- Ensure the server and client are on the same network or the server is accessible via the specified host and port.
- The [SharedFiles](http://_vscodecontentref_/2) directory should be populated with files before starting the server.
- The server and client will print logs and error messages to the console for easier debugging.

