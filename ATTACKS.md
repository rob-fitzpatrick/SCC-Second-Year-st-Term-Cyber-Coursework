# Attacks

<!--
Complete one block per attack. Replace every ___ and every <...> with your own
answer. 

Each attack must target a DIFFERENT security requirement (SR1-SR5), and must
run in both modes:
  python3 <your_attack>.py              (normal mode: the attack should FAIL)
  python3 <your_attack>.py --insecure   (insecure mode: the attack should SUCCEED)

Running against --insecure is how you show the defence is doing the work: the
same attack that fails normally succeeds once the defence is weakened. Your
script should print clearly whether the attack succeeded or failed.
-->

---

## Attack 1: Mailbox Theft

| | |
|---|---|
| Security requirement targeted | SR2, The user can not make a request as another user - server can authenticate the client. Verifies which registered client is requesting. This is so that other users can not access another users resources/messages/mailbox |
| What the attacker achieves | So if this was in normal mode, so the server does not have --insecure passed in, mallorys spoofed /GET request for bobs mailbox will be rejected with HTTP 401. This means that bobs messages remain intact and not stolen. When the server has --insecure after it, mallory can read and steal bobs pending envelope so that when bob goes to read it - or poll is called - it returns an empty list. This is because it skips the signature verification. |
| What the attacker can do (under the threat model) | Mallory is a registered client who can send requests with her own ED25519 key. She can learn (like any user) bobs client id. However, with the insecure server mode, she can set it as her own id and not have it be verfied - so she does not need bobs Ed25519 private signing key. As signature verification is skipped so she can make GET /receive requests without needing bobs key. |

**Running the attack**

```
- Normal mode (server started without --insecure)
python3 messaging_server.py
python3 mailboxAttack.py

- Insecure mode (server started with --insecure)
python3 messaging_server.py --insecure
python3 mailboxAttack.py
```

Any set-up (which programs to start first, and in what order), or "None": Restart the server before every run as usernames will already be taken. Start messaging_server.py first in one terminal, wait for it to listen. Then run mailboxAttack.py in a second terminal. Now stop the server, attack should stop on its own (ctrl c). Restart messaging_server.py with --insecure after it, then run mailboxAttack.py again.

**Expected output**
- Normal mode (attack fails): ATTACK FAILED
bob receives [{'kind': 'message', 'from': 'bded62fe0fac10e1fd376aad3c57325965ceba7617936ca44e3dc8c89a2ab124', 'text': 'secret message!!'}]
- Insecure mode (attack succeeds): ATTACK SUCCEEDED
bob receives []

**Defence**

| | |
|---|---|
| What stops the attack in normal mode? | The server checks the clients Ed25519 signature for the claimed client_id in get_caller. Mallorys signature was made with her own key so it fails against bobs registered key - so the server returns 401|
| Where (file, function, lines) | messaging_server.py, Function = get_caller(), lines 311-315 |
| What `--insecure` changes to let the attack through | get_caller only calls public_key_sign.verify(signature, message) if not insecure. So when insecure passed in, this is skipped. Nothing else is weakened bar this throughout the program|

---

## Attack 2: Eavesdrop Attack

| | |
|---|---|
| Security requirement targeted | SR5, Message confidentiality and integrity. Message contents are confidential and their integrity is protected against network attacker and curious server. Only the two clients can read them - not the server. |
| What the attacker achieves | So in normal mode, they would be able to read the encrypted message, which is of little help as they cannot decrypt so therefore cannot understand - the envelope is still printed. Whereas in insecure mode, they can get/obtain the full plaintext message by reading the envelope which is not encrypted - and will be able to see the real message. The attacker gains knowledge of the plaintext message. |
| What the attacker can do (under the threat model) | The attacker acts as a curious server. So envelopes are routed and sent correctly but it also stores them as they pass through. The _request is wrapped with the eavesdrop server function - so it copies the body of any POST /send. Then the curious server returns the real/original request onto the real server so the message arrives as normal but we have seen it and copied it - and the message is unchanged. This is done after the client builds the envelope but before TLS hides it. TLS stays on in both modes. The attack never decrypts anything, it just looks for plaintext.|

**Running the attack**

```
 - Normal mode (eavesdropAttack started without --insecure)
python3 messaging_server.py
python3 eavesdropAttack.py

 - Insecure Mode (eavesdropAttack started with --insecure)
python3 messaging_server.py
python3 eavesdropAttack.py --insecure
```

Any set-up (which programs to start first, and in what order), or "None": Restart the server before every run, due to usernames already being taken. Start messaging_server.py first in one terminal and wait for it to listen. Then in a second terminal start eavesdropAttack.py. Check output. Then stop the server - the attack should stop on its own (ctrl c). Now restart messaging_server.py as normal, then in the second terminal, run eavesdropAttack.py with --insecure after it.

**Expected output**
- Normal mode (attack fails): ATTACK FAILED
captured data is:  [{'from': 'e6590668a5c88eec76a6f480f5461984336b0876f3651b1e72bba52d1f590d34', 'to': '6b930ed3803b3bba83ee482f474bdc077d412c83ea850a412ce788333f0227aa', 'nonce': 'tVTY7eJZqsK/b/gW', 'ciphertext': 'XfaBA97VotWyiUvIKBwiyk7exPaw9/NZ1n05xFBOGZ2wkiEqPVK7oqX7PS4ZUl3Y5KmwSm8GYDwppzR5QcmkMoD1aA=='}]
bob receives [{'kind': 'message', 'from': 'e6590668a5c88eec76a6f480f5461984336b0876f3651b1e72bba52d1f590d34', 'text': 'hey this is a secret message, please dont eavesdrop'}]
- Insecure mode (attack succeeds): ATTACK SUCCEEDED
captured data is:  [{'from': 'd8108a121f5606852a61d5c541ef28916f018a5a1a1896e4259094639b78df5d', 'to': 'f21161f3c6d140ae8d8525ee35a58aadc75aa25052f12d724681bd34354995f7', 'text': 'hey this is a secret message, please dont eavesdrop'}]
bob receives [{'kind': 'message', 'from': 'd8108a121f5606852a61d5c541ef28916f018a5a1a1896e4259094639b78df5d', 'text': 'hey this is a secret message, please dont eavesdrop'}]

**Defence**

| | |
|---|---|
| What stops the attack in normal mode? | Every message that the client sends is encyrpted with AESGCM. There is a key that is from X25519 exchange and HKDF. The envelope does not have a text field, it has a cipher text field that is unreadable. TLS is not what stops it, as it is taken before. So it is just this encryption that stops it |
| Where (file, function, lines) | messaging_client.py, send_message, unprotect_message, send_message lines 598-614, unprotect messasge line 685 |
| What `--insecure` changes to let the attack through | send_message, if --insecure is true, skips the encryption and puts the message into the envelope as plaintext. So  Unprotect message reads the envelope directly without decyrpting, so the recipient still gets the message. request signing stays on and TLS is on, it is only encryption that is disabled so when you eavesdrop, you can read it. |
