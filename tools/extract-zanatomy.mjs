// Izvlači mišiće kojih nema u BodyParts3D paketu iz Z-Anatomy modela i poravnava ih s našim tijelom.
//
// Upotreba: node tools/extract-zanatomy.mjs <muscular.glb> <izlaz.json>
// Izvor: https://github.com/nqwrc/3d-anatomy (public/models/muscular.glb)
// Licenca: Z-Anatomy, CC BY-SA 4.0; izvedeno iz BodyParts3D (© DBCLS). Koristimo samo mišiće.
import { readFileSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import draco3d from 'draco3dgltf';

const [glb, outFile] = process.argv.slice(2);
if (!glb || !outFile) { console.error('Upotreba: node tools/extract-zanatomy.mjs <muscular.glb> <izlaz.json>'); process.exit(1); }
const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'draco3d.decoder': await draco3d.createDecoderModule() });
const doc = await io.read(glb);
const nodes = doc.getRoot().listNodes();

// Mišići koje uzimamo (Z-Anatomy naziv -> naš naziv; .r = desna strana, .l = lijeva).
const WANT = [
  [/^Latissimus dorsi muscle/, 'latissimus dorsi'],
  [/^Rectus abdominis muscle/, 'rectus abdominis'],
  [/^Internal abdominal oblique muscle/, 'internal oblique'],
  [/^Transversus abdominis muscle/, 'transversus abdominis'],
  [/^Quadratus lumborum muscle/, 'quadratus lumborum'],
  [/^Multifidus (lumborum|thoracis|colli) muscle/, 'multifidus'],
];
// Zajednički mišići trupa za poravnanje (Z-Anatomy, naš naziv).
const REF = [
  ['Transverse part of trapezius muscle', 'Transverse part of {s} trapezius'],
  ['Ascending part of trapezius muscle', 'Ascending part of {s} trapezius'],
  ['External abdominal oblique muscle', '{S} external oblique'],
  ['Serratus anterior muscle', '{S} serratus anterior'],
  ['Rhomboid major muscle', '{S} rhomboid major'],
  ['Gluteus maximus muscle', '{S} gluteus maximus'],
  ['Gluteus medius muscle', '{S} gluteus medius'],
  ['Psoas major muscle', '{S} psoas major'],
];

function worldVerts(n) {
  const w = n.getWorldMatrix(), P = [], I = [];
  const flip = w[0] * (w[5] * w[10] - w[6] * w[9]) - w[4] * (w[1] * w[10] - w[2] * w[9]) + w[8] * (w[1] * w[6] - w[2] * w[5]) < 0;
  for (const p of n.getMesh()?.listPrimitives() || []) {
    const a = p.getAttribute('POSITION'), base = P.length / 3, ix = p.getIndices();
    for (let i = 0; i < a.getCount(); i++) { const v = a.getElement(i, []);
      P.push(w[0] * v[0] + w[4] * v[1] + w[8] * v[2] + w[12], w[1] * v[0] + w[5] * v[1] + w[9] * v[2] + w[13], w[2] * v[0] + w[6] * v[1] + w[10] * v[2] + w[14]); }
    const cnt = ix ? ix.getCount() : a.getCount();
    for (let t = 0; t < cnt; t += 3) { const g = k => base + (ix ? ix.getScalar(t + k) : t + k); I.push(...(flip ? [g(0), g(2), g(1)] : [g(0), g(1), g(2)])); }
  }
  return { P, I };
}
const bounds = P => { const lo = [9, 9, 9], hi = [-9, -9, -9]; for (let i = 0; i < P.length; i += 3) for (let a = 0; a < 3; a++) { lo[a] = Math.min(lo[a], P[i + a]); hi[a] = Math.max(hi[a], P[i + a]); } return [lo, hi]; };

// Naše tijelo (BodyParts3D) za usporedbu.
const meta = JSON.parse(readFileSync(join(root, 'assets/tijelo/tijelo.json'), 'utf8'));
const q = new Int16Array(readFileSync(join(root, 'assets/tijelo/tijelo.bin')).buffer.slice(0, meta.vertices * 6));
const ours = name => { const p = meta.parts.find(p => p.n.toLowerCase() === name.toLowerCase()); if (!p) return null; const P = [];
  for (let v = p.vo; v < p.vo + p.v; v++) for (let a = 0; a < 3; a++) P.push((meta.lo[a] + meta.hi[a]) / 2 + q[v * 3 + a] / 32767 * (meta.hi[a] - meta.lo[a]) / 2); return bounds(P); };

// Poravnanje po osi: c_naš = k * c_Z + d (najmanji kvadrati na rubovima okvira).
const pairs = [[], [], []];
for (const [z, u] of REF) for (const [sz, s] of [['.r', 'right'], ['.l', 'left']]) {
  const zn = nodes.find(n => n.getName() === z + sz); const ub = ours(u.replace('{s}', s).replace('{S}', s[0].toUpperCase() + s.slice(1)));
  if (!zn || !ub) continue; const zb = bounds(worldVerts(zn).P);
  for (let a = 0; a < 3; a++) pairs[a].push([zb[0][a], ub[0][a]], [zb[1][a], ub[1][a]]);
}
const fit = pairs.map(pp => { const n = pp.length, mx = pp.reduce((s, p) => s + p[0], 0) / n, my = pp.reduce((s, p) => s + p[1], 0) / n;
  const k = pp.reduce((s, p) => s + (p[0] - mx) * (p[1] - my), 0) / pp.reduce((s, p) => s + (p[0] - mx) ** 2, 0); return [k, my - k * mx]; });
const err = pairs.map((pp, a) => Math.max(...pp.map(p => Math.abs(fit[a][0] * p[0] + fit[a][1] - p[1]))));
console.log('parova', pairs[0].length / 2, 'poravnanje', fit.map(f => f.map(x => x.toFixed(4)).join(' ')), 'najveća greška (m)', err.map(e => e.toFixed(3)));

const out = [];
for (const n of nodes) {
  const w = WANT.find(([re]) => re.test(n.getName())); if (!w) continue;
  const side = n.getName().endsWith('.r') ? 'Right' : 'Left';
  const { P, I } = worldVerts(n);
  for (let i = 0; i < P.length; i += 3) for (let a = 0; a < 3; a++) P[i + a] = fit[a][0] * P[i + a] + fit[a][1];
  out.push({ name: `${side} ${w[1]}`, src: n.getName(), positions: P.map(x => +x.toFixed(5)), indices: I });
  console.log(n.getName().padEnd(40), '->', `${side} ${w[1]}`, 'vrhova', P.length / 3, 'trokuta', I.length / 3);
}
writeFileSync(outFile, JSON.stringify({ izvor: 'Z-Anatomy (CC BY-SA 4.0), izvedeno iz BodyParts3D (© DBCLS)', fit, parts: out }));
