from socket import *
from threading import Thread

# Receive messages from the server as long as possible. This function will be run in another thread.
def receive():
    while True:
        try:
            msg = client_socket.recv(BUFSIZE).decode()
            print(msg)
        except (KeyboardInterrupt, OSError):
            break


# Set up server connection            
BUFSIZE = 1024
server_host = "localhost"
server_port = 12345
server_addr = (server_host, server_port)
client_socket = socket(AF_INET, SOCK_STREAM) 
client_socket.connect(server_addr) 
print("Connected to server at %s:%s" % server_addr)

# Create and start the receiving thread
receive_thread = Thread(target=receive)
receive_thread.start()

try:
    # Keep asking for user input and sending the message to the server until the user types "[quit]"
    while True:
        msg = input("> ")
        client_socket.send(msg.encode())
        if msg == "[quit]":
            print("Quitting...")
            break
except KeyboardInterrupt:
    client_socket.close()

# Close the connection.
client_socket.close()
print("Connection closed.")