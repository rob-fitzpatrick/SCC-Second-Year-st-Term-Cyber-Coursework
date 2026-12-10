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

## Attack 1: <Mailbox Theft>

| | |
|---|---|
| Security requirement targeted | <SR2, The user can not make a request as another user - server can authenticate the client. Verifies which registered client is requesting. This is so that other users can not access another users resources/messages/mailbox> |
| What the attacker achieves | So if this was in normal mode, so the server does not have --insecure passed in, mallorys spoofed /GET request for bobs mailbox will be rejected with HTTP 401. This means that bobs messages remain intact and not stolen. When the server has --insecure after it, mallory can read and steal bobs mailbox so that when bob goes to read it - or poll is called - it returns an empty list. This is because it skips the signature verification. |
| What the attacker can do (under the threat model) | Mallory is a client who is valid and a registered client who can send requests with her own ED25519 key. She can can learn (like any user) bobs client id. However, with the insecure server mode, she can set it as her own id and not have it be verfied - so she does not need bobs Ed25519 private signing key. As signature verification is skipped so she can make GET requests without needing bobs key. |

**Running the attack**

```
- Normal mode (server started without --insecure)
python3 messaging_server.py
python3 mailboxAttack.py

- Insecure mode (server started with --insecure)
python3 messaging_server.py --insecure
python3 mailboxAttack.py
```

Any set-up (which programs to start first, and in what order), or "None": Start messaging_server.py first in one terminal, wait for it to listen. Then run mailboxAttack.py in a second terminal. Now stop both. Restart messaging_server.py with --insecure after it, then run mailboxAttack.py again.

**Expected output**
- Normal mode (attack fails): ATTACK FAILED
bob receives [{'kind': 'message', 'from': 'bded62fe0fac10e1fd376aad3c57325965ceba7617936ca44e3dc8c89a2ab124', 'text': 'secret message!!'}]
- Insecure mode (attack succeeds): ATTACK SUCCEEDED
bob receives []

**Defence**

| | |
|---|---|
| What stops the attack in normal mode? | ___ |
| Where (file, function, lines) | ___ |
| What `--insecure` changes to let the attack through | ___ |

---

## Attack 2: <name>

| | |
|---|---|
| Security requirement targeted | <which SR (SR1-SR5), and what it requires> |
| What the attacker achieves | ___ |
| What the attacker can do (under the threat model) | ___ |

**Running the attack**

```
<command to run the attack in normal mode>
<command to run the attack in insecure mode>
```

Any set-up (which programs to start first, and in what order), or "None": ___

**Expected output**
- Normal mode (attack fails): ___
- Insecure mode (attack succeeds): ___

**Defence**

| | |
|---|---|
| What stops the attack in normal mode? | ___ |
| Where (file, function, lines) | ___ |
| What `--insecure` changes to let the attack through | ___ |
