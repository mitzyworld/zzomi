# Pravi stranice vježbi iz šablona tools/sablon-vjezba.html (ravni potisak) i postavki ispod.
# Upotreba: python3 tools/gen-vjezbe.py
# Svaka vježba: tekst (naslov, ravan, os), mišići po ulogama s kontrakcijama, položaj tijela, put ruku, oprema, kamera.
import json, os, re

ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = open(os.path.join(ROOT, 'tools/sablon-vjezba.html'), encoding='utf-8').read()
V = 'v=2026112906'

# ---------- Mišići ----------
MIS = {
 'prsni': (['Veliki prsni mišić', 'm. pectoralis major', 'Veliki prsni mišić'], '/pectoralis major/i',
   {'pog': 'front', 'g': 'Prsa', 'dl': 'Dijelovi', 'd': ['Ključnični dio (gornji)', 'Prsnokosno-rebreni dio (srednji)', 'Trbušni dio (donji)'],
    'f': ['Fleksija, adukcija i unutarnja rotacija ramena', 'Horizontalna adukcija ramena'], 'o': ['Mali prsni mišić (m. pectoralis minor)', 'Prednji nazubljeni mišić (m. serratus anterior)']}),
 'pdelt': (['Prednji dio deltoidnog mišića', 'm. deltoideus, pars clavicularis', 'Deltoidni mišić, prednji dio'], '/clavicular part of .*deltoid/i',
   {'pog': 'front', 'g': 'Ramena', 'f': ['Fleksija ramena', 'Horizontalna adukcija i unutarnja rotacija ramena'], 'o': ['Srednji dio deltoidnog mišića', 'Stražnji dio deltoidnog mišića', 'Rotacijska manšeta']}),
 'triceps': (['Troglavi mišić nadlaktice', 'm. triceps brachii', 'Triceps'], '/triceps brachii/i',
   {'pog': 'back', 'g': 'Nadlaktica', 'dl': 'Tri glave', 'd': ['Duga glava (prelazi i rameni zglob)', 'Lateralna glava', 'Medijalna glava'],
    'f': ['Ekstenzija lakta', 'Duga glava: i ekstenzija ramena'], 'o': ['Dvoglavi mišić nadlaktice (m. biceps brachii)', 'Nadlaktični mišić (m. brachialis)']}),
 'biceps': (['Dvoglavi mišić nadlaktice', 'm. biceps brachii', 'Biceps'], '/biceps brachii/i',
   {'pog': 'front', 'g': 'Nadlaktica', 'dl': 'Dvije glave', 'd': ['Duga glava', 'Kratka glava'],
    'f': ['Fleksija lakta i supinacija podlaktice', 'U flyu drži lakat blago savijen (izometrijski)'], 'o': ['Troglavi mišić nadlaktice (m. triceps brachii)', 'Nadlaktični mišić (m. brachialis)']}),
 'manseta': (['Rotacijska manšeta', 'm. supraspinatus, m. infraspinatus, m. teres minor, m. subscapularis', 'Mišići rotacijske manšete'], '/supraspinatus|infraspinatus|teres minor|subscapularis/i',
   {'pog': 'back', 'g': 'Ramena', 'dl': 'Mišići', 'd': ['Nadgrebeni mišić (m. supraspinatus)', 'Podgrebeni mišić (m. infraspinatus)', 'Mali obli mišić (m. teres minor)', 'Podlopatični mišić (m. subscapularis)'],
    'f': ['Drže glavu nadlaktične kosti u čašici ramenog zgloba', 'Rotacije ramena'], 'o': ['Deltoidni mišić (m. deltoideus)']}),
 'lopatice': (['Trapezasti i rombasti mišići', 'm. trapezius, mm. rhomboidei', 'Mišići koji drže lopatice'], '/trapezius|rhomboid/i',
   {'pog': 'back', 'g': 'Leđa', 'dl': 'Mišići', 'd': ['Trapezasti mišić (m. trapezius)', 'Rombasti mišići (mm. rhomboidei)'],
    'f': ['Retrakcija lopatica (skupljanje)', 'Drže lopatice skupljene i stabilne'], 'o': ['Najširi leđni mišić (m. latissimus dorsi)', 'Uspravljač kralježnice (m. erector spinae)']}),
 'trbuh': (['Trbuh', 'm. rectus abdominis, mm. obliqui, m. transversus abdominis', 'Mišići prednjeg trbušnog zida'], '/rectus abdominis|external oblique|internal oblique|transversus abdominis/i',
   {'pog': 'front3', 'g': 'Trbuh', 'dl': 'Mišići', 'd': ['Ravni trbušni mišić (m. rectus abdominis)', 'Vanjski kosi (m. obliquus externus abdominis)', 'Unutarnji kosi (m. obliquus internus abdominis)', 'Poprečni trbušni (m. transversus abdominis)'],
    'f': ['Fleksija trupa; rotacija', 'Stabilizacija kralježnice i zdjelice (izometrijski)'], 'o': []}),
 'sdelt': (['Stražnji dio deltoidnog mišića', 'm. deltoideus, pars spinalis', 'Deltoidni mišić, stražnji dio'], '/spinal part of .*deltoid/i',
   {'pog': 'back', 'g': 'Ramena', 'f': ['Ekstenzija i horizontalna abdukcija ramena', 'Vanjska rotacija ramena'], 'o': ['Prednji dio deltoidnog mišića', 'Srednji dio deltoidnog mišića']}),
}

def potisak(pred, ime, dn='↓ Spuštanje', up='↑ Podizanje', klupa=True):
    """Potisak: rame horizontalna abdukcija/adukcija, lakat fleksija/ekstenzija."""
    dno = 'koči spuštanje' if dn.startswith('↓') else 'koči vraćanje'
    return [('ag', 'prsni', ('ITE', f'{dno} {pred}'.strip()), ('ITK', 'horizontalna adukcija ramena')),
            ('ag', 'pdelt', ('ITE', dno), ('ITK', 'horizontalna adukcija i fleksija ramena')),
            ('si', 'triceps', ('ITE', 'koči fleksiju lakta'), ('ITK', 'ekstenzija lakta')),
            ('st', 'manseta', ('IM', 'centrira glavu nadlaktične kosti'), ('IM', 'centrira glavu nadlaktične kosti')),
            ('st', 'lopatice', ('IM', 'drže lopatice skupljene'), ('IM', 'drže lopatice skupljene')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('an', 'sdelt', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Rame', 'horizontalna abdukcija'), ('Lakat', 'fleksija')], [('Rame', 'horizontalna adukcija'), ('Lakat', 'ekstenzija')]], dn, up

def fly(dn='↓ Spuštanje', up='↑ Podizanje', rame_dn='horizontalna abdukcija', rame_up='horizontalna adukcija'):
    """Fly: rame horizontalna abdukcija/adukcija, lakat blago savijen i miruje."""
    koci = 'koči otvaranje ruku'
    return [('ag', 'prsni', ('ITE', koci), ('ITK', rame_up + ' ramena')),
            ('si', 'pdelt', ('ITE', koci), ('ITK', 'pomaže ' + rame_up.split()[-1] + 'i')),
            ('st', 'manseta', ('IM', 'centrira glavu nadlaktične kosti'), ('IM', 'centrira glavu nadlaktične kosti')),
            ('st', 'lopatice', ('IM', 'drže lopatice skupljene'), ('IM', 'drže lopatice skupljene')),
            ('st', 'biceps', ('IM', 'drži lakat blago savijen'), ('IM', 'drži lakat blago savijen')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('an', 'sdelt', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Rame', rame_dn), ('Lakat', 'blago savijen, miruje')], [('Rame', rame_up), ('Lakat', 'blago savijen, miruje')]], dn, up

# ---------- Položaji tijela (kutovi u stupnjevima; trup: 0 uspravno, -90 leži na leđima, + naginje naprijed) ----------
LEZI = {'trup': -90, 'kuk': [0, .56, .315], 'noge': [-75, 15, 0]}
KOSO = {'trup': -60, 'kuk': [0, .53, .3], 'noge': [-82, 8, 0]}
SJEDI = {'trup': -8, 'kuk': [0, .5, 0], 'noge': [-88, 2, 0]}
STOJI = {'trup': 12, 'kuk': [0, .885, 0], 'noge': [0, 0, 0]}

# Put ruku (desna ruka, koordinate tijela: x u stranu (- = van), y prema glavi, z prema naprijed).
# u = nadlaktica, f = podlaktica; [0] = ruke ispružene / zajedno, [1] = najniža / najotvorenija točka.
POT_RAVNO = {'u': [[-.05, -.12, .99], [-.88, -.32, -.35]], 'f': [[-.04, -.1, .99], [.08, -.04, 1]]}
POT_KOSO = {'u': [[-.04, .42, .9], [-.82, -.36, -.45]], 'f': [[-.03, .45, .89], [.04, .3, .95]]}
POT_SPRAVA = {'u': [[-.05, -.15, .99], [-.85, -.3, -.42]], 'f': [[-.04, -.12, .99], [.05, -.1, 1]]}
POT_KONV = {'u': [[.14, -.18, .97], [-.85, -.3, -.42]], 'f': [[.18, -.14, .97], [.05, -.1, 1]]}
FLY_RAVNO = {'u': [[.12, -.05, .99], [-.95, -.12, -.25]], 'f': [[.42, -.05, .9], [-.85, -.1, .3]]}
FLY_KOSO = {'u': [[.12, .42, .9], [-.95, .02, -.3]], 'f': [[.42, .4, .82], [-.85, .1, .3]]}
FLY_SPRAVA = {'u': [[.12, -.08, .99], [-.95, -.05, -.25]], 'f': [[.42, -.08, .9], [-.85, -.05, .32]]}
CROSS = {'u': [[.22, -.6, .77], [-.88, .35, -.2]], 'f': [[.32, -.62, .72], [-.8, .32, .35]]}

KAM_LEZI = {'pos': [-1.85, 1.85, -2.05], 'look': [-.05, .62, .05], 'fov': 33}
KAM_KOSO = {'pos': [-1.9, 1.9, -1.7], 'look': [0, .78, .05], 'fov': 34}
KAM_SJEDI = {'pos': [-1.75, 1.55, 1.95], 'look': [0, .92, 0], 'fov': 37}
KAM_STOJI = {'pos': [-2.1, 1.6, 2.6], 'look': [0, 1.05, 0], 'fov': 40}

VJ = [
 dict(slug='chest-press-sprava', br=41, naziv='Chest press na spravi', en='machine chest press',
      opis='Sjedeći na spravi, leđa uz naslon, ručke u visini prsa.',
      tijelo=SJEDI, ruke=POT_SPRAVA, kam=KAM_SJEDI, oprema=['sjedalo', ['poluge', [-.55, 1.75, -.3]]],
      sad=potisak('', '', '← Vraćanje', '→ Potisak')),
 dict(slug='kosi-bench-smith', br=42, naziv='Kosi bench na Smith spravi', en='Smith machine incline bench press',
      opis='Kosa klupa (oko 30°), šipka vođena okomitim vodilicama Smith sprave; naglasak na ključnični (gornji) dio prsnog mišića.',
      tijelo=KOSO, ruke=POT_KOSO, kam=KAM_KOSO, oprema=['klupa', 'sipka'], sad=potisak('šipke', '')),
 dict(slug='potisak-sprava-konvergentni', br=43, naziv='Potisak na spravi (konvergentni)', en='converging chest press',
      opis='Sjedeći na spravi; ručke se pri potisku približavaju jedna drugoj (konvergentna putanja).',
      tijelo=SJEDI, ruke=POT_KONV, kam=KAM_SJEDI, oprema=['sjedalo', ['poluge', [-.68, 1.8, -.35]]],
      sad=potisak('', '', '← Vraćanje', '→ Potisak')),
 dict(slug='pec-deck', br=44, naziv='Pec Deck (Machine Fly)', en='machine fly',
      opis='Sjedeći na spravi, leđa uz naslon; ruke u visini ramena, laktovi blago savijeni.',
      tijelo=SJEDI, ruke=FLY_SPRAVA, kam=KAM_SJEDI, oprema=['sjedalo', ['poluge', [-.16, 1.55, -.05]]],
      sad=fly('← Vraćanje', '→ Spajanje')),
 dict(slug='kosi-potisak-bucice', br=45, naziv='Kosi potisak s bučicama', en='incline dumbbell press',
      opis='Kosa klupa (oko 30°), stopala na podu, lopatice skupljene; naglasak na ključnični (gornji) dio prsnog mišića.',
      tijelo=KOSO, ruke=POT_KOSO, kam=KAM_KOSO, oprema=['klupa', 'bucice'], sad=potisak('bučica', '')),
 dict(slug='ravni-potisak', br=46, naziv='Ravni potisak s bučicama', en='flat dumbbell press',
      opis='Ležeći na ravnoj klupi, stopala na podu, lopatice skupljene.',
      tijelo=LEZI, ruke=POT_RAVNO, kam=KAM_LEZI, oprema=['klupa', 'bucice'], sad=potisak('bučica', '')),
 dict(slug='kosi-fly', br=47, naziv='Kosi fly s bučicama', en='incline dumbbell fly',
      opis='Kosa klupa (oko 30°); laktovi blago savijeni i ne mijenjaju kut, ruke se otvaraju u luku.',
      tijelo=KOSO, ruke=FLY_KOSO, kam=KAM_KOSO, oprema=['klupa', 'bucice'], sad=fly()),
 dict(slug='ravni-fly', br=48, naziv='Ravni fly s bučicama', en='flat dumbbell fly',
      opis='Ležeći na ravnoj klupi; laktovi blago savijeni i ne mijenjaju kut, ruke se otvaraju u luku.',
      tijelo=LEZI, ruke=FLY_RAVNO, kam=KAM_LEZI, oprema=['klupa', 'bucice'], sad=fly()),
 dict(slug='cable-crossover', br=49, naziv='Cable crossover', en='cable fly',
      opis='Stojeći između dviju sajli s gornjih kolotura, trup blago nagnut naprijed; ruke se spajaju ispred tijela prema dolje.',
      ravan='transverzalna i frontalna (kombinirano)', os='longitudinalna i sagitalna',
      tijelo=STOJI, ruke=CROSS, kam=KAM_STOJI, oprema=[['sajle', [-.95, 2.05, -.15]]],
      sad=fly('← Vraćanje', '→ Spajanje', 'horizontalna abdukcija i abdukcija', 'horizontalna adukcija i adukcija')),
]

def js(o): return json.dumps(o, ensure_ascii=False)

def build(v):
    s = BASE
    def sub(a, b):
        nonlocal s
        assert a in s, (v['slug'], a[:60]); s = s.replace(a, b, 1)
    def between(start, end, new):
        nonlocal s
        i = s.index(start); j = s.index(end, i); s = s[:i] + new + s[j:]
    mis, zgl, dn, up = v['sad']
    sub('<title>Ravni potisak s bučicama: mišići</title>', f"<title>{v['naziv']}: mišići</title>")
    sub('<h1>Ravni potisak s bučicama</h1><div class="en">flat dumbbell press</div>', f"<h1>{v['naziv']}</h1><div class=\"en\">{v['en']}</div>")
    sub('<b>Ravan:</b> transverzalna (horizontalna)<br><b>Osa:</b> longitudinalna (uzdužna)',
        f"<b>Ravan:</b> {v.get('ravan', 'transverzalna (horizontalna)')}<br><b>Osa:</b> {v.get('os', 'longitudinalna (uzdužna)')}")
    sub('aria-label="3D tijelo izvodi ravni potisak s bučicama na klupi,', f"aria-label=\"3D tijelo izvodi vježbu {v['naziv']},")
    sub('<p class="ft">Ležeći na ravnoj klupi, stopala na podu, lopatice skupljene.', f"<p class=\"ft\">{v['opis']}")
    M = [[r, *MIS[k][0]] for r, k, _, _ in mis]
    SIDES = [{'c': 'L', 't': dn, 'j': zgl[0], 'm': [list(a) for _, _, a, _ in mis]},
             {'c': 'R', 't': up, 'j': zgl[1], 'm': [list(b) for _, _, _, b in mis]}]
    between('const M=[', 'const stage=', f"const M={js(M)};\nconst SIDES={js(SIDES)};\n")
    between('const INF=[', 'const esc=', f"const INF={js([MIS[k][2] for _, k, _, _ in mis])};\n")
    between('const MRE=[', '// Zglobovi u mirovanju', 'const MRE=[' + ','.join(MIS[k][1] for _, k, _, _ in mis) + '];\n')
    cfg = {'trup': v['tijelo']['trup'], 'kuk': v['tijelo']['kuk'], 'noge': v['tijelo']['noge'], 'ruke': v['ruke'], 'kam': v['kam'], 'oprema': v['oprema']}
    between('// Položaj na klupi:', 'const restU=',
        f"// Postavke vježbe (položaj tijela, put ruku, kamera, oprema): tools/gen-vjezbe.py.\nconst CFG={js(cfg)};\n"
        "// Tijelo: zakret trupa oko osi x, kuk postavljen na zadanu točku.\n"
        "const G=(()=>{const a=CFG.trup*Math.PI/180,c=Math.cos(a),s=Math.sin(a),hy=.885*c+.02*s,hz=.885*s-.02*c;"
        "return new THREE.Matrix4().makeTranslation(CFG.kuk[0],CFG.kuk[1]-hy,CFG.kuk[2]-hz).multiply(new THREE.Matrix4().makeRotationX(a))})();\n")
    sub("  const u=V3(-.05,-.12,.99).normalize().lerp(V3(-.88,-.32,-.35).normalize(),t).normalize(),f=V3(-.04,-.1,.99).normalize().lerp(V3(.08,-.04,1).normalize(),t).normalize();",
        "  const L=(p)=>V3(...p[0]).normalize().lerp(V3(...p[1]).normalize(),t).normalize(),u=L(CFG.ruke.u),f=L(CFG.ruke.f);")
    sub("  const D=Math.PI/180,ft=15*D,fs=105*D,ff=90*D;",
        "  // Noge: kut natkoljenice, potkoljenice i stopala u prostoru, preračunat u kut prema trupu.\n  const D=Math.PI/180,ft=(CFG.noge[0]-CFG.trup)*D,fs=(CFG.noge[1]-CFG.trup)*D,ff=(CFG.noge[2]-CFG.trup)*D;")
    between('  box(.3,.06,1.15,pad,0,.41,-.05);', '  // Brojevi na tijelu', OPREMA)
    sub("  camera.position.set(-1.85,1.85,-2.05);camera.lookAt(-.05,.62,.05);camera.fov=33*Math.max(1,.62/camera.aspect);camera.updateProjectionMatrix();\n"
        "  const g=GR.clone().applyMatrix4(segs[5]),g2=mir(GR).applyMatrix4(segs[7]);bells[0].position.copy(g);bells[1].position.copy(g2);",
        "  camera.position.set(...CFG.kam.pos);camera.lookAt(...CFG.kam.look);camera.fov=CFG.kam.fov*Math.max(1,.62/camera.aspect);camera.updateProjectionMatrix();\n"
        "  const g=GR.clone().applyMatrix4(segs[5]),g2=mir(GR).applyMatrix4(segs[7]);eqUpd.forEach(f=>f(g,g2));")
    sub("  const act=[.55+.45*t,.5+.4*t,.45+.4*t,.6,.6,.55,.15];",
        "  const act=M.map(m=>({ag:.55+.45*t,si:.45+.4*t,st:.6,an:.15})[m[0]]);")
    sub("const OFF=[[6,-16],[-24,-6],[14,8],[-26,10],[-30,26],[10,-12],[4,30]];",
        "const OFF=[[6,-16],[-24,-6],[14,8],[-26,10],[-30,26],[10,-12],[4,30],[-8,18]];")
    sub("  cents.forEach((c,i)=>{v.copy(c.p).applyMatrix4(segs[c.seg]).project(camera);labs[i].style.transform=`translate(${(v.x+1)/2*w+OFF[i][0]}px,${(1-v.y)/2*h+OFF[i][1]}px)`});",
        "  // Brojevi: pozicija na mišiću, pa razmicanje dok se ne prestanu preklapati.\n"
        "  const P=cents.map((c,i)=>{v.copy(c.p).applyMatrix4(segs[c.seg]).project(camera);return[(v.x+1)/2*w+OFF[i][0]*.5,(1-v.y)/2*h+OFF[i][1]*.5]});\n"
        "  for(let it=0;it<12;it++)for(let i=0;i<P.length;i++)for(let j=i+1;j<P.length;j++){const dx=P[j][0]-P[i][0],dy=P[j][1]-P[i][1],d=Math.hypot(dx,dy)||1,m=26;if(d<m){const k=(m-d)/2/d;P[i][0]-=dx*k;P[i][1]-=dy*k;P[j][0]+=dx*k;P[j][1]+=dy*k}}\n"
        "  P.forEach((q,i)=>labs[i].style.transform=`translate(${q[0]}px,${q[1]}px)`);")
    sub("let renderer,scene,camera,meshes=[],uni,labs=[],cents=[],dirty=true,ready=false,rt,bells=[],props=[];",
        "let renderer,scene,camera,meshes=[],uni,labs=[],cents=[],dirty=true,ready=false,rt,bells=[],props=[],eqUpd=[];\nif(location.hash.includes('solo'))document.body.classList.add('solo');")
    s = re.sub(r'v=20261129\d\d', V, s)
    os.makedirs(os.path.join(ROOT, v['slug']), exist_ok=True)
    open(os.path.join(ROOT, v['slug'], 'index.html'), 'w', encoding='utf-8').write(s)

# Oprema: klupa / sjedalo, bučice, šipka sa Smith vodilicama, poluge sprave, sajle. Jednostavni oblici, prigušene boje.
OPREMA = r"""  const W=p=>V3(...p).applyMatrix4(G),A=CFG.trup*Math.PI/180,mir3=p=>[-p[0],p[1],p[2]];
  const cyl=(r,mat)=>{const o=new THREE.Mesh(new THREE.CylinderGeometry(r,r,1,14),mat);scene.add(o);props.push(o);return o};
  const between=(o,a,b)=>{const d=b.clone().sub(a);o.position.copy(a).add(b).multiplyScalar(.5);o.scale.set(1,Math.max(d.length(),1e-4),1);o.quaternion.setFromUnitVectors(V3(0,1,0),d.normalize())};
  const post=(p,h)=>{box(.06,h,.06,metal,p.x,h/2,p.z);box(.36,.03,.06,metal,p.x,.015,p.z)};
  const floor=new THREE.Mesh(new THREE.CircleGeometry(1.3,64),new THREE.MeshBasicMaterial({color:0x6f86ff,transparent:true,opacity:.06}));floor.rotation.x=-Math.PI/2;floor.position.set(0,0,.1);scene.add(floor);props.push(floor);
  const hip=W([0,.885,-.02]);
  for(const e of CFG.oprema){const [k,arg]=Array.isArray(e)?e:[e];
    if(k==='klupa'){
      if(CFG.trup<=-85){const b=box(.3,1.25,.06,pad,0,0,0);b.position.copy(W([0,1.05,-.16]));b.rotation.x=A;post(W([0,.6,-.16]),W([0,.6,-.16]).y-.03);post(W([0,1.5,-.16]),W([0,1.5,-.16]).y-.03)}
      else{const b=box(.3,.8,.06,pad,0,0,0);b.position.copy(W([0,1.3,-.16]));b.rotation.x=A;
        const st=box(.3,.06,.4,pad,hip.x,hip.y-.12,hip.z+.1);post(V3(0,0,hip.z+.1),hip.y-.15);
        const lo=W([0,1.0,-.2]);box(.06,.06,Math.abs(lo.z-hip.z),metal,0,.35,(lo.z+hip.z)/2);post(W([0,1.25,-.2]),W([0,1.25,-.2]).y-.05)}}
    if(k==='sjedalo'){const b=box(.32,.75,.07,pad,0,0,0);b.position.copy(W([0,1.2,-.17]));b.rotation.x=A;
      box(.34,.07,.42,pad,hip.x,hip.y-.12,hip.z+.1);post(V3(0,0,hip.z+.1),hip.y-.16);box(.08,1.6,.08,metal,0,.8,W([0,1.2,-.26]).z)}
    if(k==='bucice')for(let i=0;i<2;i++){const g=new THREE.Group(),h=new THREE.Mesh(new THREE.CylinderGeometry(.014,.014,.16,16),metal);h.rotation.z=Math.PI/2;g.add(h);
      for(const sx of[-.095,.095]){const pl=new THREE.Mesh(new THREE.CylinderGeometry(.058,.058,.045,6),plate);pl.rotation.z=Math.PI/2;pl.position.x=sx;g.add(pl)}
      scene.add(g);props.push(g);eqUpd.push((a,b)=>g.position.copy(i?b:a))}
    if(k==='sipka'){const bar=cyl(.014,metal),pl=[0,1].map(()=>{const p=new THREE.Mesh(new THREE.CylinderGeometry(.11,.11,.04,24),plate);p.rotation.z=Math.PI/2;scene.add(p);props.push(p);return p});
      const r=[cyl(.02,metal),cyl(.02,metal)];let z0=null;
      eqUpd.push((a,b)=>{const m=a.clone().add(b).multiplyScalar(.5);between(bar,V3(-.7,m.y,m.z),V3(.7,m.y,m.z));pl[0].position.set(-.6,m.y,m.z);pl[1].position.set(.6,m.y,m.z);
        if(z0===null)z0=m.z;r.forEach((o,i)=>between(o,V3(i?.68:-.68,0,z0),V3(i?.68:-.68,2.05,z0)))})}
    if(k==='poluge'){for(let i=0;i<2;i++){const p=V3(...(i?mir3(arg):arg)),rod=cyl(.022,metal),hd=cyl(.018,metal);
      box(.07,p.y,.07,metal,p.x,p.y/2,p.z);eqUpd.push((a,b)=>{const g=i?b:a;between(rod,p,g);between(hd,g.clone().add(V3(0,-.07,0)),g.clone().add(V3(0,.07,0)))})}}
    if(k==='sajle'){for(let i=0;i<2;i++){const p=V3(...(i?mir3(arg):arg)),c=cyl(.004,new THREE.MeshBasicMaterial({color:0x9fb4ff,transparent:true,opacity:.7})),hd=cyl(.018,metal);
      box(.1,p.y+.12,.1,metal,p.x+(i?.06:-.06),(p.y+.12)/2,p.z);const pu=new THREE.Mesh(new THREE.CylinderGeometry(.045,.045,.03,20),plate);pu.rotation.z=Math.PI/2;pu.position.copy(p);scene.add(pu);props.push(pu);
      eqUpd.push((a,b)=>{const g=i?b:a;between(c,p,g);between(hd,g.clone().add(V3(0,-.06,0)),g.clone().add(V3(0,.06,0)))})}}
  }
"""

if __name__ == '__main__':
    import sys
    only = sys.argv[1:]
    for v in VJ:
        if not only or v['slug'] in only: build(v); print('napisano', v['slug'])
