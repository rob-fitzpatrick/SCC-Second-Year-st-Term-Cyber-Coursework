import sys, os
from messaging_client import MessagingClient, ServerError

# looks at command line, if --insecure is there, sets constant. This is then passed into the messaging clients
INSECURE = "--insecure" in sys.argv
PORT = 8443

# Add statefiles
statefiles = {"aliceAttack.state", "bobAttack.state", "malloryAttack.state"}

for item in statefiles:
    if os.path.exists(item):
        os.remove(item)

secret ="hey this is a secret message, please dont eavesdrop"
try:
    # adding the users and conncecting them
    alice = MessagingClient("localhost", PORT, "aliceAttack.state", "alice", insecure=INSECURE)
    bob = MessagingClient("localhost", PORT, "bobAttack.state", "bob", insecure=INSECURE)
    alice.connect()
    bob.connect()

    captured = []
    # Saving the original reqyuest as we will overwrite it so then later will rewrite it as the normal to send it to the server
    actualrequest = alice._request

    # So this basically accts as a middleman, it intercepts requests to alice , it appends the info the the captured list.
    # Then it returns the actual request whcih was saved above so that it reamins uncahnged and gets sent to the actual server.
    def eavesropServer(method, path, body=None, authenticated=True):
        if method == "POST" and path == "/send":
            captured.append(body)
        return actualrequest(method, path, body, authenticated)

    # this swaps alices normal request for the function above - no brackets as we dont want it to be called yet - it gets called in send message
    alice._request = eavesropServer
    # Send message which then triggers eavesdrop
    alice.send_message(bob.client_id, secret)

    # This is the check to see if it has worked. As we know the message as we act as sender aswel as eavedropper. So check if the message is the same as the one above - if it is (so not encrypted), then the attack has sucsseeded, if it hasnt (encrypted), then it has failed.
    if len(captured) == 0:
        print("error, nothing captuered")
    elif secret in str(captured[0]):
        print("ATTACK SUCCEEDED")
        print("captured data is: ", captured)
    else:
        print("ATTACK FAILED")
        print("captured data is: ", captured)

    # poll bobs mailbox to check the data/message was delivered normally 
    print("bob receives", bob.poll_once())
except Exception as e:
    print("errocr", e)

# delete all statefiles used
for item in statefiles:
    if os.path.exists(item):
        os.remove(item)