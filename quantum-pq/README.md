# Is it quantum-safe? Make post-quantum keys and test any website

The code from the Glue Coder video "I Tested 11 Big Websites. Are They Quantum-Safe?". You need **Node.js 24.5 or newer**
(it ships OpenSSL 3.5, which has ML-KEM). Check with `node -p process.versions.openssl` (should print 3.5 or higher). No packages to install.

## 1. Is my browser quantum-safe?
Open any site, press Ctrl+Shift+I (DevTools), then Ctrl+Shift+P, type `security`, Enter. Look at the **Connection** line.
`X25519MLKEM768` = old lock (X25519) + new quantum-safe lock (ML-KEM-768), both at once.

## 2. Old locks vs the new lock: size and speed
```
node keys.mjs
```
Makes RSA-2048, X25519 and ML-KEM-768 keys, prints each public key size (DER format) and how long one key takes.
Our run (MEASURED.txt): ML-KEM-768 key 1206 bytes vs RSA 294, but 0.032 ms vs 35.3 ms to make.

## 3. How two computers share a secret with ML-KEM
```
node handshake.mjs
```
Alice makes a key pair, Bob locks a random secret with her public key (encapsulate), Alice opens it (decapsulate). Same secret on both sides.

## 4. Which websites speak post-quantum?
```
node check.mjs chatgpt.com github.com your-site.com
```
Offers ONLY `X25519MLKEM768`. YES = the site accepted it. NO = it didn't, and the checker connects again to show the old lock it uses.
"NO" does not mean hacked: the connection is still encrypted today, just not protected against "harvest now, decrypt later".
Results change as sites upgrade; ours from Dec 8 2026 are in MEASURED.txt.
