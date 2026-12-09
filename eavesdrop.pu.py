import sys, os
from messaging_client import MessagingClient, ServerError

INSECURE = "--insecure" in sys.argv
PORT = 8443

statefiles = {"aliceAttack.state", "bobAttack.state", "malloryAttack.state"}

for item in statefiles:
    if os.path.exists(item):
        os.remove(item)

secret  ="hey"
try:
    # adding the users and conncecting them
    alice = MessagingClient("localhost", PORT, "aliceAttack.state", "alice", insecure=INSECURE)
    bob = MessagingClient("localhost", PORT, "bobAttack.state", "bob", insecure=INSECURE)
    bob.state["client_id"] = bob.client_id
    alice.connect()
    bob.connect()

    captured = []
    actualrequest = alice._request

    def eavesropServer(method, path, body=None, authenticated=True):
        if method == "POST" and path == "/send":
            captured.append(body)
        return actualrequest(method, path, body, authenticated)

    alice._request = eavesropServer
    alice.send_message(bob.client_id, secret)

    if len(captured) == 0:
        print("error, nothing captuered")
    if secret in str(captured[0]):
        print("Attack successded")
        print(captured)
    else:
        print("atack failed")
        print("captured", captured)

    print(bob.poll_once())
except Exception as e:
    print("errocr", {e})

