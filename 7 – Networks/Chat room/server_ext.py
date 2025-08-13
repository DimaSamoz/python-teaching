from threading import Thread
from socket import *

# Handle communication through a single client connection.
# This function runs in parallel with the main thread for each of the connected clients.
def handle_client(client_socket, client_address):
    # Client was prompted to enter their name
    name = client_socket.recv(BUFSIZE).decode()
    while name in clients: # Keep asking if there is a name clash
        client_socket.send("Name already taken, please enter a different one: ".encode())
        name = client_socket.recv(BUFSIZE).decode()
    welcome_msg = f"Welcome {name}! If you ever want to quit, type [quit] to exit, or [help] to see the available commands."
    client_socket.send(welcome_msg.encode())
    notification_msg = name + " has joined the chat!"
    broadcast(notification_msg)         # Let everyone in the chat know that a new user joined
    clients[name] = {"sock": client_socket, "rsa": "", "style": ""}
    try:
        while True:
            # Receive and broadcast client message
            msg = client_socket.recv(BUFSIZE)
            msg_str = msg.decode()
            
            ## Case split on the commands      
            # Quit chat
            if msg_str == "":
                continue
            elif msg_str == "[quit]":
                client_socket.close()
                del clients[name]
                broadcast(f"{name} has left the chat.")
                print("%s:%s has disconnected." % client_addr)
                break 
            # List users
            elif msg_str == "[list]":
                rows = ["\n  {0}\t{1}".format(nm, p["rsa"]) for nm, p in clients.items()]
                user_list = "The currently connected users:" + "".join(rows)
                client_socket.send(user_list.encode())
            # Send private message
            elif  "[to:" in msg_str:
                recipient = msg_str[4:msg_str.rfind("]")]
                if recipient not in clients:
                    client_socket.send(f"Username {recipient} not found!".encode())
                    continue
                dir_msg = msg_str[msg_str.rfind("]") + 2:]
                clients[recipient]["sock"].send(f"({name}): {dir_msg}".encode())
            # Change username 
            elif "[change]" in msg_str:
                new_name = msg_str[9:]
                if new_name in clients:
                    client_socket.send("Name already taken!".encode())
                    continue
                broadcast(f"{name} changed their name to {new_name}!")
                clients[new_name] = clients[name]
                del clients[name]
                name = new_name
            # Set up RSA encryption
            elif "[rsa]" in msg_str:
                pubkey = msg_str[6:]
                clients[name]["rsa"] = msg_str[6:]
                broadcast(f"{name} set up RSA encryption with public key {pubkey}.")
            # Relay RSA-encrypted message
            elif "[encrypt" in msg_str:
                pkey = msg_str[9:msg_str.rfind("]")]
                enc_msg = msg_str[msg_str.rfind("]") + 2:]
                recipient = pkey
                # Replace public key with name (if found)
                for nm, d in clients.items():
                    if d["rsa"] == pkey:
                        recipient = nm
                broadcast(f"{name} (to {recipient}): {enc_msg}")
            # Change style
            elif "[style]" in msg_str:
                code = msg_str[8:]
                clients[name]["style"] = f"\033[{code}m"
            # List command help
            elif msg_str == "[help]":
                help_msg = ("The available commands are:"
                            "\n  [list]: list the current users"
                            "\n  [to:<name>] <message>: send a message to only a single user"
                            "\n  [rsa]: set up RSA encryption and broadcast public key to users"
                            "\n  [encrypt:pk1:pk2] <message>: send RSA-encrypted message to user with public key '(pk1, pk2)'"
                            "\n  [decrypt] <enc_message>: decrypt an encrypted message"
                            "\n  [change] <new_name>: change username to new_name"
                            "\n  [style] num1;...;numK: sequence of ANSI codes to style text:"
                            "\n                         30-37: text colour"
                            "\n                         40-47: background colour"                            
                            "\n                         e.g. '31;46' gives red text on cyan background"
                            "\n  [help]: show this help"
                            "\n  [quit]: quit the chat")
                client_socket.send(help_msg.encode())
            # Send normal message
            else:
                # Add ANSI styling
                message = "{0}: {1}{2}\033[0m".format(name, clients[name]["style"], msg_str)
                broadcast(message)
    except error: # In case client terminates without typing "[quit]"
                client_socket.close()
                del clients[name]
                broadcast(f"{name} has left the chat.")
                print("%s:%s has disconnected." % client_addr)
        
# Send a message to every connected client, except the names in the optional list
def broadcast(msg, exc=[]):
    """Broadcasts a message to all the clients."""
    print("  " + msg)
    for name, sock in clients.items():
        if name not in exc:
            sock["sock"].send(msg.encode())

# Set up server
BUFSIZE = 1024
clients = {}
rsa_keys = {}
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
