const BASE6 = 6n;
const POW6_4 = 6n ** 4n;   // 1296n  (fits in 11 bits: 0..2047)
const POW6_15 = 6n ** 15n; // 470184984576n (fits in 40 bits: 0..1099511627775)

// slots: { kiteInKite, kiteInHat, hatInMeta, supers: [s0, s1, ..., s18] } (up to 19 levels)
function pack64({ kiteInKite, kiteInHat, hatInMeta, supers = [] }) {
  let lo4 = 0n;
  for (let i = 3; i >= 0; i--) lo4 = lo4 * BASE6 + BigInt(supers[i] ?? 0);

  let hi15 = 0n;
  for (let i = 18; i >= 4; i--) hi15 = hi15 * BASE6 + BigInt(supers[i] ?? 0);

  return (hi15 << 24n)
       | (lo4 << 13n)
       | (BigInt(hatInMeta & 0x3) << 11n)
       | (BigInt(kiteInHat & 0x7) << 8n)
       | BigInt(kiteInKite & 0xFF);
}

function unpack64(id) {
  const b = BigInt(id);
  const kiteInKite = Number(b & 0xFFn);
  const kiteInHat  = Number((b >> 8n) & 0x7n);
  const hatInMeta  = Number((b >> 11n) & 0x3n);

  const supers = [];
  let lo4 = (b >> 13n) & 0x7FFn;
  for (let i = 0; i < 4; i++) { supers.push(Number(lo4 % BASE6)); lo4 /= BASE6; }

  let hi15 = b >> 24n;
  for (let i = 4; i < 19; i++) { supers.push(Number(hi15 % BASE6)); hi15 /= BASE6; }

  return { kiteInKite, kiteInHat, hatInMeta, supers };
}
