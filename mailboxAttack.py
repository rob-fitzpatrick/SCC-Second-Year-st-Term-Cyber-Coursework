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
    alice.connect()
    bob.connect()
    malllory.connect()

    # send message to bob
    alice.send_message(bob.client_id, "securet message")
    Malloryid = malllory.client_id
    Bobid = bob.client_id
    # set mallories id to bobs id
    malllory.state["client_id"] = Bobid
    try:
        # get requet (but obviusoly mallories id is bobs id)
        reply = malllory._request("GET", "/receive")
        envelopes = reply["envelopes"]
        if len(envelopes) != 0:
            # if there are envelopes in there - it has successfully got them
            print("Attack succedded!")
    except ServerError as e:
        if e.status == 401:
            # unauthorised
            print("Attack failed")
        else:
            print("erroer")

    # set mallories id back to her own
    malllory.state["client_id"] = Malloryid
    # call poll to beck that bob has nothing in his "mailbox"
    x = bob.poll_once()
    print("bob receives",x)
except:
    print("Could not run")

# delete all statefiles used.
for item in statefiles:
    if os.path.exists(item):
        os.remove(item)