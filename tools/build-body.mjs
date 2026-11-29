// Izvlači mišiće, kostur i kožu iz BodyParts3D 4.0 (preko Human Atlas paketa),
// pojednostavljuje ih za web i piše assets/tijelo/tijelo.bin + tijelo.json.
//
// Upotreba: node tools/build-body.mjs <mapa s atlas.json i body-N.bin>
// Izvor podataka: https://github.com/ashemag/human-atlas (public/models)
// Licenca podataka: BodyParts3D, © The Database Center for Life Science, CC BY 4.0
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { MeshoptSimplifier } from 'meshoptimizer';

const src = process.argv[2];
if (!src) { console.error('Upotreba: node tools/build-body.mjs <mapa>'); process.exit(1); }
const out = join(dirname(fileURLToPath(import.meta.url)), '..', 'assets', 'tijelo');
await MeshoptSimplifier.ready;

const atlas = JSON.parse(readFileSync(join(src, 'atlas.json'), 'utf8'));
const KEEP = { muscular: 'm', skeletal: 'k', integumentary: 's' };
// Ciljani broj trokuta po sustavu (cijeli model ~2,3 mil.; ovo je ~10 %).
const BUDGET = { m: 110000, k: 30000, s: 24000 };

// Mišićne skupine iz kataloga vježbi (Modul 5, Dio B).
const GROUPS = [
  ['noge', /rectus femoris|vastus|biceps femoris|semitendinosus|semimembranosus|gluteus|adductor (magnus|longus|brevis)|pectineus|gracilis|sartorius/i],
  ['listovi', /gastrocnemius|soleus/i],
  ['hiper', /iliocostalis|longissimus (thoracis|lumborum)|spinalis thoracis/i],
  ['ledja', /trapezius|rhomboid|teres major|infraspinatus/i],
  ['ramena', /deltoid/i],
  ['prsa', /pectoralis major/i],
  ['ruke', /biceps brachii|triceps brachii|brachialis|brachioradialis/i],
  ['trbuh', /external oblique|psoas major|iliacus/i],
];
const groupOf = n => (GROUPS.find(([, re]) => re.test(n)) || [''])[0];

// Izbačeno: dlake te duboki ili sitni mišići koji se izvana ne vide (rebreni, grkljan, oči, šaka i stopalo).
const SKIP = /eyebrow|pubic hair|lip$|intercostal|rotator|diaphragm|transversus thoracis|subcostal|levator(es)? costa|intertransvers|interspinal|arytenoid|aryepiglott|cricoarytenoid|cricothyroid|thyro|pharyn|glossus|palat|uvula|constrictor|ocul|rectus (superior|inferior|medialis|lateralis)$|^(left |right )?(superior|inferior) oblique$|tarsal|stapedius|tympani|digit|hallucis|pollicis|interosse|lumbrical|quadratus plantae|opponens|palmaris brevis/i;
const parts = atlas.parts.filter(p => KEEP[p.system] && !SKIP.test(p.name));
const total = {};
for (const p of parts) { const s = KEEP[p.system]; total[s] = (total[s] || 0) + p.indexCount / 3; }

const chunks = new Map();
const chunk = i => { if (!chunks.has(i)) chunks.set(i, readFileSync(join(src, `body-${i}.bin`))); return chunks.get(i); };

// Globalni okvir za kvantizaciju položaja u Int16.
const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
for (const p of parts) for (let a = 0; a < 3; a++) { lo[a] = Math.min(lo[a], p.bounds[0][a]); hi[a] = Math.max(hi[a], p.bounds[1][a]); }

const recs = [], posChunks = [], nrmChunks = [], idxChunks = [];
let vTotal = 0, iTotal = 0;
for (const p of parts) {
  const s = KEEP[p.system], b = chunk(p.chunk);
  const buf = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
  const pos = new Float32Array(buf, p.positions, p.vertexCount * 3);
  const nrm = new Int16Array(buf, p.normals, p.vertexCount * 3);
  const idx = new Uint32Array(buf, p.indices, p.indexCount);
  const ratio = Math.min(1, BUDGET[s] / total[s]);
  const target = Math.max(24, Math.floor(p.indexCount * ratio / 3) * 3);
  // Šavovi (isti položaj, razdvojene normale) blokiraju pojednostavljenje: prvo spoji vrhove po položaju.
  const weld = new Map(), canon = new Uint32Array(p.vertexCount);
  for (let v = 0; v < p.vertexCount; v++) {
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
  recs.push({ n: p.name, s, g: s === 'm' ? groupOf(p.name) : '', v: remap.size, i: simp.length, vo: vTotal, io: iTotal });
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
  izvor: 'BodyParts3D 4.0, © The Database Center for Life Science, CC BY 4.0 (https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html). Prilagodba: Human Atlas (MIT) i ova skripta; pojednostavljeno, kvantizirano.',
  lo, hi, vertices: vTotal, indices: iTotal, nrmOffset: posBytes, idxOffset: posBytes + nrmBytes, parts: recs,
}));
const tri = s => recs.filter(r => r.s === s).reduce((a, r) => a + r.i / 3, 0);
console.log(`dijelova ${recs.length}, trokuta: mišići ${tri('m')}, kostur ${tri('k')}, koža ${tri('s')}, bin ${(bin.byteLength / 1e6).toFixed(2)} MB`);
const g = {}; for (const r of recs) if (r.g) g[r.g] = (g[r.g] || 0) + 1; console.log('skupine', g);
console.log('koža:', recs.filter(r => r.s === 's').map(r => r.n).join(', '));
