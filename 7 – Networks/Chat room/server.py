from threading import Thread
from socket import *

# Handle communication through a single client connection.
# This function runs in parallel with the main thread for each of the connected clients.
def handle_client(client_socket, client_address):
    # Client was prompted to enter their name
    name = client_socket.recv(BUFSIZE).decode()
    welcome_msg = f"Welcome {name}! If you ever want to quit, type [quit] to exit."
    client_socket.send(welcome_msg.encode())
    notification_msg = name + " has joined the chat!"
    broadcast(notification_msg)         # Let everyone in the chat know that a new user joined
    clients[name] = client_socket
    try:
        while True:
            # Receive and broadcast client message
            msg = client_socket.recv(BUFSIZE)
            msg_str = msg.decode()
            if msg_str == "":
                continue
            elif msg_str != "[quit]":
                broadcast(f"{name}: {msg_str}")
            else: # Client has quit
                client_socket.close()
                del clients[name]
                broadcast(f"{name} has left the chat.")
                print("%s:%s has disconnected." % client_addr)
                break
    except error: # In case client terminates without typing "[quit]"
                client_socket.close()
                del clients[name]
                broadcast(f"{name} has left the chat.")
                print("%s:%s has disconnected." % client_addr)
        
# Send a message to every connected client
def broadcast(msg):
    """Broadcasts a message to all the clients."""
    print("  " + msg)
    for sock in clients.values():
        sock.send(msg.encode())

# Set up server
BUFSIZE = 1024
clients = {}
server_host = "localhost"
server_port = 12345
server_addr = (server_host, server_port)
server_socket = socket(AF_INET,SOCK_STREAM) 
server_socket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
server_socket.bind(server_addr) 
print(f"Initialising server on port {str(server_port)}.")

# Start listening for connections
server_socket.listen(10)
print("The server is waiting for connections...")

try:
    while True: # Handle incoming client connections
        client_socket, client_addr = server_socket.accept()
        print("%s:%s has connected." % client_addr)
        client_socket.send("Greetings! Type your name and press enter: ".encode())
        # Create and start a new thread that runs "handle_client" on the two given arguments 
        Thread(target=handle_client, args=(client_socket,client_addr)).start()

except KeyboardInterrupt:
    server_socket.close()
    print("Server stopped.")