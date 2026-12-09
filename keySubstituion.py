import sys, os
from messaging_client import MessagingClient, ServerError

INSECURE = "--insecure" in sys.argv
PORT = 8443

statefiles = {"aliceAttack.state", "bobAttack.state", "malloryAttack.state"}

for item in statefiles:
    if os.path.exists(item):
        os.remove(item)

try:
    # adding the users and conncecting them
    alice = MessagingClient("localhost", PORT, "aliceAttack.state", "alice")
    bob = MessagingClient("localhost", PORT, "bobAttack.state", "bob")
    malllory = MessagingClient("localhost", PORT, "malloryAttack.state", "mallory")
    bob.state["client_id"] = bob.client_id
    alice.connect()
    bob.connect()
    malllory.connect()
    alice.send_message(bob.client_id, "securet message")
    
    
except:
    print("errocr")

x = bob.poll_once()
print(x)