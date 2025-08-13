from socket import *
from threading import Thread
import random
# The RSA algorithm, an example of asymmetric encryption: the encryption and decryption
# functions depend on two different keys, one of which is public, the other one private.
class RSA():
    def to_index(char):
        # Return the index of a capital letter, starting at A = 0
        return ord(char) - ord("A")
    def from_index(ix):
        # Return a capital letter from an index, starting at 0 = A
        return chr(ix + ord("A"))

# Choice of p, q:
# 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 
# 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 
# 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 
# 199, 211, 223, 227, 229, 233, 239, 241, 251, 257, 263, 269, 271, 

# Choice of e: 3, 5, 17, 257, 65537

    def __init__(self, p, q, e):
        # Construct the cipher using two secret prime numbers and a public parameter,
        # from which the public and private keys are computed. Optionally set a 
        # recipient for some encrypted message.
        n = p * q
        phi = (p - 1) * (q - 1)
        d = RSA.mulinv(e, phi)
        if d is None:
            new =  RSA.generate() # Try with different values
            self.pubkey = new.pubkey
            self.privkey = new.privkey
        else:
            self.pubkey = (n, e)
            self.privkey = (n, d)
        
    def generate():
        primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, \
                  61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, \
                  137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, \
                  199, 211, 223, 227, 229, 233, 239, 241, 251, 257, 263, 269, 271]
        e_choices = [3,5,17,257,65537]
        p, q = (random.sample(primes, 2))
        e = random.choice(e_choices)
        return RSA(p, q, e)

        
    def encrypt_char(key, char):
        # Encrypt a single character as multi-letter code.
        
        # Spaces encrypted as L
        if char == " ":
            return "L"
        ix = RSA.to_index(char) + 2
        n, e = key
        # Compute the code for the character using the RSA algorithm
        # applied to the public key of the recipient
        code = (ix ** e) % n
        # Translate the digits in the number code into letters
        return "".join([RSA.from_index(int(c)) for c in str(code)])
    
    def decrypt_char(key, s):
        # Encrypt a multi-letter code as a single character.

        # Ls decrypted as spaces
        if s == "L":
            return " "        
        n, d = key
        # Convert the character code into a number
        eix = int("".join([str(RSA.to_index(c)) for c in s]))
        # Convert number into index using RSA
        ix = (eix ** d) % n
        return RSA.from_index((ix - 2) % 26)
    
    
    def encrypt(key, plain):
        # Encrypt a plaintext by encrypting all the individual characters.
        
        plain_uc = plain.upper()
        # Separate code words by "K"
        return "K".join([RSA.encrypt_char(key, c) for c in plain_uc])
    
    def decrypt(key, cipher):
        # Decrypt a ciphertext by decrypting all the individual characters.

        cs = cipher.split("K")
        return "".join([RSA.decrypt_char(key, c) for c in cs])
    
    
    def send(self, to, plain):
        # Send a message to a recipient
        if isinstance(to, RSA):
            return RSA.encrypt(to.pubkey, plain)
        else:
            return RSA.encrypt(to, plain)

    def receive(self, cipher):
        # Receive an encrypted message
        return RSA.decrypt(self.privkey, cipher)
        
    
    def sign(self, message):
        # Digitally sign a message
        return RSA.encrypt(self.privkey, message)
    
    def verify(self, fro, dsig):
        # Verify someone's digital signature
        return RSA.decrypt(fro.pubkey, dsig)
            
    ## Mathematical helper functions
    
    def xgcd(a, b):
        # Extended Euclidean algorithm to find the greatest common divisor g of a and b,
        # as well as two coefficients x and y such that g = a * x + b * y.
        x0, x1, y0, y1 = 0, 1, 1, 0
        while a != 0:
            q, b, a = b // a, a, b % a
            y0, y1 = y1, y0 - q * y1
            x0, x1 = x1, x0 - q * x1
        return b, x0, y0

    def mulinv(a, b):
        # Return the multiplicative inverse of a modulo b.
        """return x such that (x * a) % b == 1"""
        g, x, _ = RSA.xgcd(a, b)
        if g == 1:
            return x % b
        else:
            return None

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

rsa = None

try:
    # Keep asking for user input and sending the message to the server until the user types "[quit]"
    while True:
        msg = input("> ")
        if msg == "[rsa]":  # Set up RSA encryption
            if rsa:
                print("RSA encryption already set up!")
                continue
            rsa = RSA.generate()
            client_socket.send(("[rsa] %s:%s" % rsa.pubkey).encode())
        elif "[encrypt" in msg:
            if not rsa:
                print("RSA encryption not set up, run '[rsa]' first!")
                continue
            pub1, pub2 = [int(n) for n in msg[9:msg.rfind("]")].split(":")]
            plain_msg = msg[msg.rfind("]") + 2:]
            enc_msg = rsa.send((pub1, pub2), plain_msg)
            client_socket.send(("[encrypt:%s:%s] %s" % (pub1, pub2, enc_msg)).encode())
        elif "[decrypt]" in msg:
            if not rsa:
                print("RSA encryption not set up, run '[rsa]' first!")
                continue            
            cipher_msg = msg[msg.rfind("]") + 2:]
            print(rsa.receive(cipher_msg))
        elif msg == "[quit]":
            client_socket.send(msg.encode())            
            print("Quitting...")
            break
        else:  # Send normal message
            client_socket.send(msg.encode())
            
except KeyboardInterrupt:
    client_socket.close()

# Close the connection.
client_socket.close()
print("Connection closed.")
