# Secure Messaging System: README

<!--
HOW TO COMPLETE THIS FILE
- Replace every ___ with your own answer. 
- Keep answers short: one or two sentences is usually enough.
- "Where" means the file, the function, and the line numbers, e.g. messaging_client.py, protect_message, lines 120-138
  Check the line numbers are correct in the version you submit.
- If you have not fully met a requirement, say so and explain what is missing.
-->

---

## 1. Keys

List every key or key pair your system uses, one per row. The first row is a
worked example showing the level of detail expected; replace it with your own.

| Key | Algorithm | Long-term or short-term? | Held by | Used for | Created in (file, function, lines) |
|---|---|---|---|---|---|
| *(example)* User encryption key pair | RSA | Long-term | Each user (private); others hold the public half | Encrypting messages to this user so only the user can decrypt | messaging_client.py, create_identity, lines 00-00 |
This is only an example of the detail and format expected, not a suggested design.
| key agreement key pair | X25519  | Long-term | User holds private key, public key given to server and then to peers (when looked up) | the users private key and peers public creates the shared secret which is then the message key. Public half also creates client_id | messaging_client.py, create_identity (289-291), stored lines (321-323) |
| Signing key pair | ED25519 | Long-term | Users holds private key, public key given to server and then to peers (when looked up) | Signing every authenticated request to server, server checks against registered key. Also used to create client_id | messaging_client.py, create_identity (294-295), stored (321-323) |
| Peer shared key | X25519 exchange followed by HKDF, SHA256 32 bytes - derived key which is then used for the AESGCM| Long-term | Both clients, not server | Encrypting and Authenticating for send_message and then the reverse for decrypting it in unprotect_messsage | messaging_client.py, agree_key (557-570) |
| Certificate and server TLS pair | RSA, self signed, good for 365 days | Long-term | Server holds private key server_key.pem and client holds certificate server_cert.pem  | Authenticates server to clients, and TLS setup | messaging_server.py, setup_server_security (210-244) |
---

## 2. Security requirements

For each requirement, explain in one or two sentences how your design meets it, then point to the code that does it. 
If you did not fully meet it, say what is missing instead.

### SR1: Secure channel to the server
> Traffic between a client and the server is confidential and cannot be modified undetected, and a client can tell it is talking to the genuine server rather than an impostor.

| | |
|---|---|
| How your design meets this | Server uses HTTPS, so all traffic between client and server is encrypted and its integrity is protected by TLS. A certificate (self signed) is generated using RSA and is valid for 365 days. The client sets the certificate as the only one it trusts, so it can tell the true server from an imposter server. |
| Where (file, function, lines) | messaging_server.py, setup_server_security (196-246) and in messaging_client.py, URL_SCHEME = https (134), server_options (389, 411) |

### SR2: The server can authenticate a client 
> A user cannot make requests as another user.

| | |
|---|---|
| How your design meets this | When requests are sent, they always carry proof of identity. The method, path, body, nonce are signed with the ED25519 key and it sends id, nonce and signature as headers. For the server, the public key is looked up with the id, then it verfies the signature. If it is not verified it returns 401. No one can register their own key under someone elses client id, as server only accepts a registration where the keys hash to the id. The server is also protected against replay attacks by keeping track of all nonces used.|
| Where (file, function, lines) | messaging_client.py, auth_headers (413-451), messaging_server.py, get_caller (255-327), check_registration (477-481) |

### SR3: Two clients establish a shared secret key
> Two clients can establish a shared secret key that the server, and anyone else, cannot learn.

| | |
|---|---|
| How your design meets this | For every client, they create their shared secret from the long term X25519 private key and the peers public key. Both sides get the same thing, and no key is sent over the network. The secret is then passed into HKDF-SHA256 to give a 32byte key. Peers public key is checked against client id too in verify_contact_keys |
| Where (file, function, lines) | messaging_client.py, agree_key (545-572), inital keys created in create_identity (285) and agree_key is called from send_message and unprotect_message (575-595), (644-666)|

### SR4: Two clients can authenticate each other
> Each client can verify the identity of the other.

| | |
|---|---|
| How your design meets this | The client_id is the SHA-256 of the X25519 public key and the ED25519 public key. When a client looks someone up, verify_contact_keys remakes the hash from the keys and compares it with the id, if these do not equal each other a Security Error is raised. Once the keys are verified, only the true owner of the private key can derive the shared key from it, so if it decrypts, it came from that peer. |
| Where (file, function, lines) | messaging_client.py, create_identity (285-334), verify_contact_keys (511-542), messaging_server.py check_registration (477-481)|

### SR5: Message confidentiality and integrity
> Message contents are confidential and their integrity is protected against both a network attacker and a curious server. Only the two clients, and not the server, can read or alter the message contents undetected.

| | |
|---|---|
| How your design meets this | Every message is encrypted with AESGCM, with the key that only the clients have. The server only handles the ciphertext, and never has the key. AESGCM detects changes in every message and each message gets a fresh 12 byte nonce. It also remebers every nonce that has been accepted, so you cannot send the same message twice. The sender and receiver ids are added as associated data, so a message cannot be redirected|
| Where (file, function, lines) | messaging_client.py, send_message (575-615), unprotect_message (644-698), handle_envelope (632-634), messaging_server.py check_envelope (508-509) |

Limitations
I think error checking could have been better, most errors are generic except Security Error, if I had known and researched different types that would have been better for debugging and for when errors happen.
When envelopes are read, the mail box is cleared (why my mailbox attack is bad too)

--Insecure changes
Mailbox attack changes the messaging_server in get_caller - skips signature check
Eavesdrop attack changes the messaging_client in send_message and unprotect_message - send message sends plaintext and unprotect message reads it

---
