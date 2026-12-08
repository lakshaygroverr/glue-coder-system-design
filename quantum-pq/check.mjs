// Glue Coder lab: does a website speak post-quantum?  node check.mjs chatgpt.com github.com ...
// Step 1 offers ONLY the new hybrid lock X25519MLKEM768. If the site can't do it, the handshake fails,
// and step 2 connects normally to show which old-style lock it uses instead.
import tls from 'node:tls';

const hello = (host, opts) => new Promise((ok) => {
  const s = tls.connect({host, port: 443, servername: host, minVersion: 'TLSv1.3', ...opts}, () => {
    const k = s.getEphemeralKeyInfo(); s.end(); ok(k.name || k.type || 'yes');
  });
  s.on('error', () => ok(null));
  s.setTimeout(8000, () => { s.destroy(); ok(null); });
});

for (const host of process.argv.slice(2)) {
  if (await hello(host, {ecdhCurve: 'X25519MLKEM768'})) console.log(`${host.padEnd(16)} YES  quantum-safe lock (X25519MLKEM768)`);
  else console.log(`${host.padEnd(16)} NO   old lock only (${(await hello(host, {})) || 'no answer'})`);
}
