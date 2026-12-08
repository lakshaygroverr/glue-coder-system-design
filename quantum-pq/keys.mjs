// Glue Coder lab: old locks vs new locks. Real key sizes + timing on this machine.  node keys.mjs
import crypto from 'node:crypto';

const time = (fn, n) => { const t = process.hrtime.bigint(); for (let i = 0; i < n; i++) fn(); return Number(process.hrtime.bigint() - t) / 1e6 / n; };
const der = (k) => k.publicKey.export({type: 'spki', format: 'der'}).length;

console.log(`OpenSSL ${process.versions.openssl}, Node ${process.versions.node}\n`);
for (const [name, gen, n] of [
  ['RSA-2048', () => crypto.generateKeyPairSync('rsa', {modulusLength: 2048}), 5],
  ['X25519', () => crypto.generateKeyPairSync('x25519'), 200],
  ['ML-KEM-768', () => crypto.generateKeyPairSync('ml-kem-768'), 200],
]) {
  const k = gen();
  console.log(`${name.padEnd(11)} public key ${String(der(k)).padStart(5)} bytes (DER)   keygen ${time(gen, n).toFixed(3)} ms`);
}
