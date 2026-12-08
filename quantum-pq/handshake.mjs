// Glue Coder lab: how two computers share a secret with ML-KEM (the new quantum-safe lock).  node handshake.mjs
import crypto from 'node:crypto';

// 1. Alice makes a key pair and sends her PUBLIC key
const alice = crypto.generateKeyPairSync('ml-kem-768');

// 2. Bob locks a random secret with it (encapsulate) and sends back only the locked box
const {sharedKey: bobSecret, ciphertext} = crypto.encapsulate(alice.publicKey);
console.log(`locked box (ciphertext): ${ciphertext.length} bytes`);

// 3. Alice opens the box with her PRIVATE key (decapsulate)
const aliceSecret = crypto.decapsulate(alice.privateKey, ciphertext);

console.log(`Bob's secret:   ${bobSecret.toString('hex').slice(0, 32)}...`);
console.log(`Alice's secret: ${aliceSecret.toString('hex').slice(0, 32)}...`);
console.log(`same secret? ${bobSecret.equals(aliceSecret)}`);
