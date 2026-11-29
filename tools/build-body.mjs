// Izvlači mišiće, kostur i kožu iz BodyParts3D 4.0 (preko Human Atlas paketa),
// pojednostavljuje ih za web i piše assets/tijelo/tijelo.bin + tijelo.json.
//
// Upotreba: node tools/build-body.mjs <mapa s atlas.json i body-N.bin> [dodatni-misici.json]
// Dodatni mišići (kojih nema u BodyParts3D paketu) dolaze iz tools/extract-zanatomy.mjs (Z-Anatomy, CC BY-SA 4.0).
// Izvor podataka: https://github.com/ashemag/human-atlas (public/models)
// Licenca podataka: BodyParts3D, © The Database Center for Life Science, CC BY 4.0
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { MeshoptSimplifier } from 'meshoptimizer';

const src = process.argv[2], extraFile = process.argv[3];
if (!src) { console.error('Upotreba: node tools/build-body.mjs <mapa>'); process.exit(1); }
const out = join(dirname(fileURLToPath(import.meta.url)), '..', 'assets', 'tijelo');
await MeshoptSimplifier.ready;

const atlas = JSON.parse(readFileSync(join(src, 'atlas.json'), 'utf8'));
const KEEP = { muscular: 'm', skeletal: 'k', integumentary: 's' };
// Ciljani broj trokuta po sustavu (cijeli model ~2,3 mil.; ovo je ~10 %).
const BUDGET = { m: 110000, k: 30000, s: 24000 };

// Regije (skupine) se određuju na stranici po nazivu mišića.
// U izvornom paketu su neki mišići pogrešno označeni kao kosti; ovdje ih vraćamo među mišiće.
const AS_MUSCLE = /tibialis (anterior|posterior)|subscapularis/i;
const sysOf = p => AS_MUSCLE.test(p.name) ? 'm' : KEEP[p.system];

// Izbačeno: dlake te duboki ili sitni mišići koji se izvana ne vide (rebreni, grkljan, oči, šaka i stopalo).
const SKIP = /eyebrow|pubic hair|lip$|intercostal|rotator|diaphragm|transversus thoracis|subcostal|levator(es)? costa|intertransvers|interspinal|arytenoid|aryepiglott|cricoarytenoid|cricothyroid|thyro|pharyn|glossus|palat|uvula|constrictor|ocul|rectus (superior|inferior|medialis|lateralis)$|^(left |right )?(superior|inferior) oblique$|tarsal|stapedius|tympani|digit|hallucis|pollicis|interosse|lumbrical|quadratus plantae|opponens|palmaris brevis/i;
const chunks = new Map();
const chunk = i => { if (!chunks.has(i)) chunks.set(i, readFileSync(join(src, `body-${i}.bin`))); return chunks.get(i); };
// Svaki dio: naziv, sustav, položaji, normale (Int16), indeksi.
const parts = atlas.parts.filter(p => sysOf(p) && !SKIP.test(p.name)).map(p => {
  const b = chunk(p.chunk), buf = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
  return { name: p.name, s: sysOf(p), pos: new Float32Array(buf, p.positions, p.vertexCount * 3),
    nrm: new Int16Array(buf, p.normals, p.vertexCount * 3), idx: new Uint32Array(buf, p.indices, p.indexCount) };
});
if (extraFile) for (const e of JSON.parse(readFileSync(extraFile, 'utf8')).parts) {
  const pos = Float32Array.from(e.positions), idx = Uint32Array.from(e.indices), n = new Float32Array(pos.length);
  for (let t = 0; t < idx.length; t += 3) { // glatke normale iz trokuta
    const [a, b, c] = [idx[t] * 3, idx[t + 1] * 3, idx[t + 2] * 3];
    const u = [pos[b] - pos[a], pos[b + 1] - pos[a + 1], pos[b + 2] - pos[a + 2]], w = [pos[c] - pos[a], pos[c + 1] - pos[a + 1], pos[c + 2] - pos[a + 2]];
    const f = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
    for (const v of [a, b, c]) for (let k = 0; k < 3; k++) n[v + k] += f[k];
  }
  const nrm = new Int16Array(pos.length);
  for (let v = 0; v < pos.length; v += 3) { const l = Math.hypot(n[v], n[v + 1], n[v + 2]) || 1; for (let k = 0; k < 3; k++) nrm[v + k] = Math.round(n[v + k] / l * 32767); }
  parts.push({ name: e.name, s: 'm', pos, nrm, idx });
}
const total = {};
for (const p of parts) total[p.s] = (total[p.s] || 0) + p.idx.length / 3;

// Globalni okvir za kvantizaciju položaja u Int16.
const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
for (const p of parts) for (let i = 0; i < p.pos.length; i += 3) for (let a = 0; a < 3; a++) { lo[a] = Math.min(lo[a], p.pos[i + a]); hi[a] = Math.max(hi[a], p.pos[i + a]); }

const recs = [], posChunks = [], nrmChunks = [], idxChunks = [];
let vTotal = 0, iTotal = 0;
for (const p of parts) {
  const { s, pos, nrm, idx } = p, vertexCount = pos.length / 3, indexCount = idx.length;
  const ratio = Math.min(1, BUDGET[s] / total[s]);
  const target = Math.max(24, Math.floor(indexCount * ratio / 3) * 3);
  // Šavovi (isti položaj, razdvojene normale) blokiraju pojednostavljenje: prvo spoji vrhove po položaju.
  const weld = new Map(), canon = new Uint32Array(vertexCount);
  for (let v = 0; v < vertexCount; v++) {
    const key = `${Math.round(pos[v * 3] * 1e5)},${Math.round(pos[v * 3 + 1] * 1e5)},${Math.round(pos[v * 3 + 2] * 1e5)}`;
    if (!weld.has(key)) weld.set(key, v);
    canon[v] = weld.get(key);
  }
  const welded = idx.map(v => canon[v]);
  const [simp] = MeshoptSimplifier.simplify(welded, pos, 3, target, 0.4);
  if (simp.length < 3) continue;
  // Zbijanje: samo korišteni vrhovi.
  const remap = new Map(), local = new Uint16Array(simp.length);
  const P = [], N = [];
  for (let k = 0; k < simp.length; k++) {
    const v = simp[k];
    if (!remap.has(v)) {
      remap.set(v, remap.size);
      for (let a = 0; a < 3; a++) {
        P.push(Math.round(((pos[v * 3 + a] - lo[a]) / (hi[a] - lo[a])) * 65534 - 32767));
        N.push(Math.round(nrm[v * 3 + a] / 32767 * 127));
      }
    }
    local[k] = remap.get(v);
  }
  if (remap.size > 65535) throw new Error('Previše vrhova: ' + p.name);
  recs.push({ n: p.name, s, v: remap.size, i: simp.length, vo: vTotal, io: iTotal });
  posChunks.push(Int16Array.from(P)); nrmChunks.push(Int8Array.from(N)); idxChunks.push(local);
  vTotal += remap.size; iTotal += simp.length;
}

// Raspored: [položaji Int16 | normale Int8 (poravnato na 4) | indeksi Uint16]
const posBytes = vTotal * 6, nrmBytes = Math.ceil(vTotal * 3 / 4) * 4, idxBytes = iTotal * 2;
const bin = new Uint8Array(posBytes + nrmBytes + idxBytes);
let o = 0; for (const c of posChunks) { bin.set(new Uint8Array(c.buffer), o); o += c.byteLength; }
o = posBytes; for (const c of nrmChunks) { bin.set(new Uint8Array(c.buffer), o); o += c.byteLength; }
o = posBytes + nrmBytes; for (const c of idxChunks) { bin.set(new Uint8Array(c.buffer), o); o += c.byteLength; }

mkdirSync(out, { recursive: true });
writeFileSync(join(out, 'tijelo.bin'), bin);
writeFileSync(join(out, 'tijelo.json'), JSON.stringify({
  izvor: 'BodyParts3D 4.0, © The Database Center for Life Science, CC BY 4.0 (https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html). Prilagodba: Human Atlas (MIT) i ova skripta; pojednostavljeno, kvantizirano. Dodatni mišići (latissimus dorsi, rectus abdominis, unutarnji kosi, poprečni trbušni, quadratus lumborum, multifidus): Z-Anatomy, CC BY-SA 4.0.',
  lo, hi, vertices: vTotal, indices: iTotal, nrmOffset: posBytes, idxOffset: posBytes + nrmBytes, parts: recs,
}));
const tri = s => recs.filter(r => r.s === s).reduce((a, r) => a + r.i / 3, 0);
console.log(`dijelova ${recs.length}, trokuta: mišići ${tri('m')}, kostur ${tri('k')}, koža ${tri('s')}, bin ${(bin.byteLength / 1e6).toFixed(2)} MB`);
console.log('koža:', recs.filter(r => r.s === 's').map(r => r.n).join(', '));
