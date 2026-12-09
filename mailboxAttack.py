import sys, os
from messaging_client import MessagingClient, ServerError

INSECURE = "--insecure" in sys.argv
PORT = 8555

statefiles = {"aliceAttack.state", "bobAttack.state", "malloryAttack.state"}

for item in statefiles:
    if os.path.exists(item):
        os.remove(item)

try:
    alice = MessagingClient("localhost", PORT, "aliceAttack.state", "alice")
    bob = MessagingClient("localhost", PORT, "bobAttack.state", "bob")
    malllory = MessagingClient("localhost", PORT, "malloryAttack.state", "mallory")
    alice.connect()
    bob.connect()
    malllory.connect()

    alice.send_message(bob.client_id, "securet message")
    Malloryid = malllory.client_id
    Bobid = bob.client_id
    malllory.state["client_id"] = Bobid
    try:
        reply = malllory._request("GET", "/receive")
        envelopes = reply["envelopes"]
        if len(envelopes) != 0:
            print("Attack succedded!")
        else:
            print("Attack failed")
    except ServerError as e:
        print("attack failed", e)

    malllory.state["client_id"] = Malloryid
    x = bob.poll_once()
    print("bob receives", x)
except:
    print("Could not run")

for item in statefiles:
    if os.path.exists(item):
        os.remove(item)