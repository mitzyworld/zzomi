# Pravi stranice vježbi iz šablona tools/sablon-vjezba.html (ravni potisak) i postavki ispod.
# Upotreba: python3 tools/gen-vjezbe.py
# Svaka vježba: tekst (naslov, ravan, os), mišići po ulogama s kontrakcijama, položaj tijela, put ruku, oprema, kamera.
import json, os, re

ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = open(os.path.join(ROOT, 'tools/sablon-vjezba.html'), encoding='utf-8').read()
V = 'v=202611300252'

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


# ---------- Mišići donjeg dijela tijela ----------
MIS.update({
 'glutmax': (['Gluteus maximus', 'm. gluteus maximus', 'Veliki sjedni mišić'], '/gluteus maximus/i',
   {'pog': 'back', 'g': 'Kukovi i stražnjica (gluteusi)', 'f': ['Ekstenzija kuka', 'Vanjska rotacija kuka'], 'o': ['Srednji sjedni mišić (m. gluteus medius)', 'Mali sjedni mišić (m. gluteus minimus)']}),
 'kvad': (['Kvadriceps', 'm. quadriceps femoris', 'Četveroglavi mišić natkoljenice'], '/rectus femoris|vastus/i',
   {'pog': 'front', 'g': 'Prednja strana natkoljenice', 'dl': 'Četiri glave', 'd': ['m. rectus femoris', 'm. vastus lateralis', 'm. vastus medialis', 'm. vastus intermedius'],
    'f': ['Sve četiri glave: ekstenzija koljena', 'Rectus femoris: i fleksija kuka'], 'o': []}),
 'loza': (['Stražnja loža', 'm. biceps femoris, m. semitendinosus, m. semimembranosus', 'Hamstrinzi'], '/biceps femoris|semitendinosus|semimembranosus/i',
   {'pog': 'back', 'g': 'Stražnja strana natkoljenice', 'dl': 'Tri mišića', 'd': ['Dvoglavi mišić natkoljenice (m. biceps femoris)', 'Polutetivasti mišić (m. semitendinosus)', 'Poluopnasti mišić (m. semimembranosus)'],
    'f': ['Fleksija koljena', 'Ekstenzija kuka'], 'o': []}),
 'addmag': (['Veliki aduktor', 'm. adductor magnus', 'Veliki primicač natkoljenice'], '/adductor magnus/i',
   {'pog': 'back', 'g': 'Kukovi i stražnjica (aduktori)', 'f': ['Adukcija kuka', 'Stražnji dio: ekstenzija kuka'], 'o': ['Dugi primicač (m. adductor longus)', 'Kratki primicač (m. adductor brevis)', 'Češljasti mišić (m. pectineus)', 'Vitki mišić (m. gracilis)']}),
 'aduktori': (['Aduktori', 'm. adductor magnus, m. adductor longus, m. adductor brevis', 'Primicači natkoljenice'], '/adductor (magnus|longus|brevis)/i',
   {'pog': 'front', 'g': 'Kukovi i stražnjica (aduktori)', 'dl': 'Mišići', 'd': ['Veliki primicač (m. adductor magnus)', 'Dugi primicač (m. adductor longus)', 'Kratki primicač (m. adductor brevis)'],
    'f': ['Adukcija kuka (primicanje natkoljenice)', 'Veliki primicač: i ekstenzija kuka'], 'o': ['Češljasti mišić (m. pectineus)', 'Vitki mišić (m. gracilis)']}),
 'pecgra': (['Češljasti i vitki mišić', 'm. pectineus, m. gracilis', 'Pomoćni primicači'], '/pectineus|gracilis/i',
   {'pog': 'front', 'g': 'Kukovi i stražnjica (aduktori)', 'dl': 'Mišići', 'd': ['Češljasti mišić (m. pectineus)', 'Vitki mišić (m. gracilis)'], 'f': ['Adukcija kuka', 'Češljasti: i fleksija kuka; vitki: i fleksija koljena'], 'o': ['Veliki, dugi i kratki primicač']}),
 'glutmed': (['Gluteus medius', 'm. gluteus medius', 'Srednji sjedni mišić'], '/gluteus medius/i',
   {'pog': 'back', 'g': 'Kukovi i stražnjica (gluteusi)', 'f': ['Abdukcija kuka', 'Stabilizacija zdjelice, drži koljena u liniji stopala'], 'o': ['Veliki sjedni mišić (m. gluteus maximus)', 'Mali sjedni mišić (m. gluteus minimus)']}),
 'glutmedmin': (['Gluteus medius i minimus', 'm. gluteus medius, m. gluteus minimus', 'Srednji i mali sjedni mišić'], '/gluteus (medius|minimus)/i',
   {'pog': 'back', 'g': 'Kukovi i stražnjica (gluteusi)', 'dl': 'Mišići', 'd': ['Srednji sjedni mišić (m. gluteus medius)', 'Mali sjedni mišić (m. gluteus minimus)'], 'f': ['Abdukcija kuka', 'Stabilizacija zdjelice'], 'o': ['Veliki sjedni mišić (m. gluteus maximus)']}),
 'erector': (['Uspravljač kralježnice', 'm. erector spinae', 'Duboki mišić leđa'], '/iliocostalis|longissimus|(^|\\s)spinalis/i',
   {'pog': 'back', 'g': 'Donji dio leđa', 'dl': 'Tri stupca', 'd': ['m. iliocostalis (vanjski)', 'm. longissimus (srednji)', 'm. spinalis (unutarnji)'], 'f': ['Ekstenzija kralježnice', 'Drži leđa ravno (izometrijski)'], 'o': ['Četvrtasti slabinski mišić (m. quadratus lumborum)', 'Mnogorazdijeljeni mišić (m. multifidus)']}),
 'iliopsoas': (['Fleksori kuka', 'm. iliopsoas', 'Slabinsko-bočni mišić'], '/psoas major|iliacus/i',
   {'pog': 'front', 'g': 'Kukovi i stražnjica (fleksor kuka)', 'dl': 'Dijelovi', 'd': ['Veliki slabinski mišić (m. psoas major)', 'Bočni mišić (m. iliacus)'], 'f': ['Fleksija kuka'], 'o': ['Ostali fleksori kuka: m. rectus femoris, m. sartorius']}),
 'latiss': (['Najširi leđni mišić', 'm. latissimus dorsi', 'Najširi leđni mišić'], '/latissimus dorsi/i',
   {'pog': 'back', 'g': 'Leđa', 'f': ['Ekstenzija i adukcija ramena', 'U mrtvom dizanju drži šipku uz tijelo (izometrijski)'], 'o': ['Trapezasti mišić (m. trapezius)', 'Rombasti mišići (mm. rhomboidei)']}),
})
DOLJE = [[('Kuk', 'fleksija'), ('Koljeno', 'fleksija'), ('Gležanj', 'dorzalna fleksija')], [('Kuk', 'ekstenzija'), ('Koljeno', 'ekstenzija'), ('Gležanj', 'plantarna fleksija')]]
def iskorak():
    return [('ag', 'glutmax', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('si', 'kvad', ('ITE', 'koči fleksiju koljena'), ('ITK', 'ekstenzija koljena')),
            ('si', 'loza', ('ITE', 'koči fleksiju kuka'), ('ITK', 'pomaže ekstenziji kuka')),
            ('si', 'addmag', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('st', 'glutmed', ('IM', 'drži zdjelicu ravno i koljeno u liniji stopala'), ('IM', 'drži zdjelicu ravno i koljeno u liniji stopala')),
            ('st', 'erector', ('IM', 'drži leđa ravno'), ('IM', 'drži leđa ravno')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('an', 'iliopsoas', ('–', 'opušten'), ('–', 'opušten'))], DOLJE, '↓ Spuštanje', '↑ Podizanje'
def hinge(koljeno):
    return [('ag', 'glutmax', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('ag', 'loza', ('ITE', 'koči fleksiju kuka (istezanje)'), ('ITK', 'ekstenzija kuka')),
            ('si', 'addmag', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('st', 'erector', ('IM', 'drži leđa ravno'), ('IM', 'drži leđa ravno')),
            ('st', 'latiss', ('IM', 'drži šipku uz tijelo'), ('IM', 'drži šipku uz tijelo')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('st', 'kvad', ('IM', 'drži koljena u istom kutu'), ('IM', 'drži koljena u istom kutu')),
            ('an', 'iliopsoas', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Kuk', 'fleksija'), ('Koljeno', koljeno)], [('Kuk', 'ekstenzija'), ('Koljeno', koljeno)]], '↓ Spuštanje', '↑ Podizanje'
def sumo():
    return [('ag', 'glutmax', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('ag', 'kvad', ('ITE', 'koči fleksiju koljena'), ('ITK', 'ekstenzija koljena')),
            ('si', 'aduktori', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('si', 'loza', ('ITE', 'koči fleksiju kuka'), ('ITK', 'pomaže ekstenziji kuka')),
            ('st', 'erector', ('IM', 'drži leđa ravno'), ('IM', 'drži leđa ravno')),
            ('st', 'latiss', ('IM', 'drži šipku uz tijelo'), ('IM', 'drži šipku uz tijelo')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('an', 'iliopsoas', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Kuk', 'fleksija'), ('Koljeno', 'fleksija')], [('Kuk', 'ekstenzija'), ('Koljeno', 'ekstenzija')]], '↓ Spuštanje', '↑ Podizanje'
def kickback(koljeno_dn, koljeno_up):
    return [('ag', 'glutmax', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('si', 'loza', ('ITE', 'koči fleksiju kuka'), ('ITK', 'pomaže ekstenziji kuka')),
            ('si', 'addmag', ('ITE', 'koči fleksiju kuka'), ('ITK', 'pomaže ekstenziji kuka')),
            ('st', 'glutmed', ('IM', 'na stojećoj nozi drži zdjelicu ravno'), ('IM', 'na stojećoj nozi drži zdjelicu ravno')),
            ('st', 'erector', ('IM', 'drži leđa ravno'), ('IM', 'drži leđa ravno')),
            ('st', 'trbuh', ('IM', 'steže trup, ne dopušta prognuće u slabinama'), ('IM', 'steže trup, ne dopušta prognuće u slabinama')),
            ('an', 'iliopsoas', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Kuk (radna noga)', 'fleksija'), ('Koljeno', koljeno_dn)], [('Kuk (radna noga)', 'ekstenzija'), ('Koljeno', koljeno_up)]], '← Vraćanje', '→ Potisak'
def abdukcija():
    return [('ag', 'glutmedmin', ('ITE', 'koči primicanje'), ('ITK', 'abdukcija kuka')),
            ('si', 'glutmax', ('ITE', 'gornja vlakna koče primicanje'), ('ITK', 'gornja vlakna pomažu abdukciji')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('st', 'erector', ('IM', 'drži leđa uz naslon'), ('IM', 'drži leđa uz naslon')),
            ('an', 'aduktori', ('–', 'opušteni'), ('–', 'opušteni'))], \
           [[('Kuk', 'adukcija')], [('Kuk', 'abdukcija')]], '← Vraćanje', '→ Otvaranje'
def addukcija():
    return [('ag', 'aduktori', ('ITE', 'koče razmicanje'), ('ITK', 'adukcija kuka')),
            ('si', 'pecgra', ('ITE', 'koče razmicanje'), ('ITK', 'pomažu adukciji')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('st', 'erector', ('IM', 'drži leđa uz naslon'), ('IM', 'drži leđa uz naslon')),
            ('an', 'glutmedmin', ('–', 'opušteni'), ('–', 'opušteni'))], \
           [[('Kuk', 'abdukcija')], [('Kuk', 'adukcija')]], '← Vraćanje', '→ Spajanje'
def hiper():
    return [('ag', 'glutmax', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('si', 'loza', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('si', 'addmag', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('st', 'erector', ('IM', 'drži leđa blago zaobljena (gluteus fokus)'), ('IM', 'drži leđa blago zaobljena (gluteus fokus)')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('an', 'iliopsoas', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Kuk', 'fleksija')], [('Kuk', 'ekstenzija')]], '↓ Spuštanje', '↑ Podizanje'

KAM_BOK = {'pos': [-2.5, 1.45, 2.1], 'look': [0, .72, .05], 'fov': 42}
KAM_NOGE = {'pos': [-.9, 2.3, 1.9], 'look': [0, .5, .25], 'fov': 40}
KAM_HIPER = {'pos': [-2.5, 1.35, .7], 'look': [0, .72, -.15], 'fov': 40}
SMITH_RUKE = {'u': [-.8, -.45, -.4], 'f': [.5, .7, -.5]}
DRZI = {'u': [-.12, -.5, .86], 'f': [-.05, -.15, .99]}
KUK = dict(reg='kukovi', regn='Kukovi i stražnjica', ravan='sagitalna', os='frontalna (poprečna)')
BSS = {'trup': [18, 38], 'kuk': [[0, .78, 0], [0, .5, -.03]], 'noge': {'d': {'ik': [-.1, .072, .36]}, 'l': {'ik': [.1, .47, -.58], 'stop': 72}}}
VJ += [
 dict(slug='bugarski-iskorak-glute', br=2, naziv='Bugarski iskorak (glute fokus)', en='Bulgarian split squat, glute focus', **KUK,
      opis='Stražnje stopalo na klupi, bučice u rukama; trup nagnut naprijed i potkoljenica prednje noge što okomitija, tako da više radi gluteus.',
      tijelo=BSS, ruke='visi', kam=KAM_BOK, oprema=[['klupa_iza', -.62], 'bucice'], sad=iskorak()),
 dict(slug='bugarski-smith', br=3, naziv='Bugarski split čučanj na Smith spravi', en='Smith machine Bulgarian split squat', **KUK,
      opis='Šipka Smith sprave na gornjem dijelu leđa, stražnje stopalo na klupi; trup blago nagnut naprijed (gluteus bias).',
      tijelo={**BSS, 'trup': [24, 30]}, ruke=SMITH_RUKE, kam=KAM_BOK, oprema=[['klupa_iza', -.62], 'smith_ledja'], sad=iskorak()),
 dict(slug='iskorak-unatrag-smith', br=4, naziv='Iskorak unatrag na Smith spravi', en='Smith machine reverse lunge', **KUK,
      opis='Šipka Smith sprave na leđima; korak unatrag dok prednja noga nosi težinu, trup blago nagnut naprijed (gluteus fokus).',
      tijelo={'trup': [8, 26], 'kuk': [[0, .86, .02], [0, .5, -.1]], 'noge': {'d': {'ik': [-.1, .072, .2]}, 'l': {'ik': [[.1, .072, .02], [.1, .14, -.62]], 'stop': [0, 55]}}},
      ruke=SMITH_RUKE, kam=KAM_BOK, oprema=['smith_ledja'], sad=iskorak()),
 dict(slug='rdl', br=5, naziv='Rumunjsko mrtvo dizanje (RDL)', en='Romanian deadlift', **KUK,
      opis='Slobodna šipka u rukama; kukovi idu unatrag (hip hinge), koljena blago savijena i mirna, leđa ravna, šipka klizi uz noge.',
      tijelo={'trup': [4, 78], 'kuk': [[0, .87, 0], [0, .82, -.17]], 'noge': {'d': {'ik': [-.12, .072, 0]}, 'l': {'ik': [.12, .072, 0]}}},
      ruke='visi', kam=KAM_BOK, oprema=['sipka_slobodna'], sad=hinge('blago savijeno, miruje')),
 dict(slug='stiff-deadlift', br=7, naziv='Stiff deadlift', en='stiff-legged deadlift', **KUK,
      opis='Slobodna šipka; koljena gotovo ispružena cijelo vrijeme, pokret samo iz kuka, šipka se spušta niže nego kod RDL-a.',
      tijelo={'trup': [4, 95], 'kuk': [[0, .875, 0], [0, .85, -.1]], 'noge': {'d': {'ik': [-.12, .072, 0]}, 'l': {'ik': [.12, .072, 0]}}},
      ruke='visi', kam=KAM_BOK, oprema=['sipka_slobodna'], sad=hinge('gotovo ispruženo, miruje')),
 dict(slug='sumo-deadlift', br=8, naziv='Sumo deadlift', en='sumo deadlift', **KUK,
      opis='Široki stav, stopala i koljena okrenuta prema van, hvat unutar koljena; trup uspravniji nego kod klasičnog mrtvog dizanja.',
      tijelo={'trup': [5, 40], 'kuk': [[0, .84, 0], [0, .52, -.15]], 'noge': {'d': {'ik': [-.36, .072, 0], 'pol': [-.6, 0, .8]}, 'l': {'ik': [.36, .072, 0], 'pol': [-.6, 0, .8]}}},
      ruke='visi', kam={'pos': [-1.9, 1.4, 2.0], 'look': [0, .7, -.05], 'fov': 40}, oprema=['sipka_slobodna'], sad=sumo()),
 dict(slug='glute-kickback-sprava', br=11, naziv='Glute kickback na spravi', en='machine glute kickback', **KUK,
      opis='Prsa na jastuku sprave, ruke na ručkama; radna noga gura platformu unatrag, zdjelica ostaje ravna, bez prognuća u slabinama.',
      tijelo={'trup': 40, 'kuk': [0, .84, -.05], 'noge': {'d': {'a': [[25, -55], [50, 25], [50, 20]]}, 'l': {'ik': [.1, .072, .12]}}},
      ruke=DRZI, kam=KAM_BOK, oprema=['kickback'], sad=kickback('fleksija', 'ekstenzija')),
 dict(slug='addukcija-sprava', br=15, naziv='Addukcija na spravi', en='hip adduction machine', **{**KUK, 'ravan': 'frontalna (zbog sjedenja pokret ide vodoravno)', 'os': 'sagitalna'},
      opis='Sjedeći, leđa uz naslon, jastuci s unutarnje strane koljena; noge se primiču iz raširenog položaja.',
      tijelo={'trup': -8, 'kuk': [0, .5, 0], 'noge': {'d': {'a': [-88, 2, 0], 'abd': [0, 48], 'os': 'y'}, 'l': {'a': [-88, 2, 0], 'abd': [0, 48], 'os': 'y'}}},
      ruke={'u': [-.25, -.95, .1], 'f': [-.05, -.4, .9]}, kam=KAM_NOGE, oprema=['sjedalo', ['noge_jastuci', 'unutra']], sad=addukcija()),
 dict(slug='abdukcija-sprava', br=16, naziv='Abdukcija na spravi', en='hip abduction machine', **{**KUK, 'ravan': 'frontalna (zbog sjedenja pokret ide vodoravno)', 'os': 'sagitalna'},
      opis='Sjedeći, leđa uz naslon, jastuci s vanjske strane koljena; noge se razmiču prema van.',
      tijelo={'trup': -8, 'kuk': [0, .5, 0], 'noge': {'d': {'a': [-88, 2, 0], 'abd': [48, 0], 'os': 'y'}, 'l': {'a': [-88, 2, 0], 'abd': [48, 0], 'os': 'y'}}},
      ruke={'u': [-.25, -.95, .1], 'f': [-.05, -.4, .9]}, kam=KAM_NOGE, oprema=['sjedalo', ['noge_jastuci', 'van']], sad=abdukcija()),
 dict(slug='cable-kickback', br=17, naziv='Cable kickback', en='cable glute kickback', **KUK,
      opis='Manžeta sajle oko gležnja, ruke na stupu; radna noga ide unatrag, stopalo blago okrenuto prema van (vanjska rotacija kuka) da gluteus radi jače.',
      tijelo={'trup': 15, 'kuk': [0, .86, 0], 'noge': {'d': {'a': [[30, -8], [38, 2], [25, 0]]}, 'l': {'ik': [.1, .072, .05]}}},
      ruke=DRZI, kam=KAM_BOK, oprema=[['sajla_gleznja', [-.1, .12, .75]]], sad=kickback('blago savijeno, miruje', 'blago savijeno, miruje')),
 dict(slug='hiperekstenzija-glute', br=21, naziv='Hiperekstenzija, gluteus fokus', en='45° back extension, glute focus', **KUK,
      opis='Klupa za hiperekstenziju (45°), rub jastuka ispod kukova, stopala okrenuta prema van; gornja leđa blago zaobljena da pokret ide iz kuka.',
      tijelo={'trup': [45, 130], 'kuk': [0, .98, 0], 'noge': {'d': {'a': [45, 45, 45]}, 'l': {'a': [45, 45, 45]}}},
      ruke={'u': [.35, -.4, .85], 'f': [.9, .35, .25]}, kam=KAM_HIPER, oprema=['hiper'], sad=hiper()),
]


# ---------- Noge: prednja i stražnja strana natkoljenice, potkoljenica ----------
MIS.update({
 'listovi': (['Listovi', 'm. gastrocnemius, m. soleus', 'Troglavi mišić lista (m. triceps surae)'], '/gastrocnemius|soleus/i',
   {'pog': 'back', 'g': 'Potkoljenica', 'dl': 'Dijelovi', 'd': ['Dvoglavi mišić lista (m. gastrocnemius), dvije glave', 'Plosnati mišić (m. soleus)'],
    'f': ['Plantarna fleksija stopala', 'Gastrocnemius: i fleksija koljena (zato radi jače kad je koljeno ispruženo)'], 'o': ['Prednji goljenični mišić (m. tibialis anterior)']}),
 'tibant': (['Prednji goljenični mišić', 'm. tibialis anterior', 'Prednji goljenični mišić'], '/tibialis anterior/i',
   {'pog': 'front', 'g': 'Potkoljenica', 'f': ['Dorzalna fleksija stopala'], 'o': ['Dvoglavi mišić lista (m. gastrocnemius)', 'Plosnati mišić (m. soleus)']}),
})
def iskorak_quad():
    m, j, dn, up = iskorak()
    m = [('ag', 'kvad', ('ITE', 'koči fleksiju koljena'), ('ITK', 'ekstenzija koljena')),
         ('ag', 'glutmax', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka'))] + [x for x in m if x[1] not in ('kvad', 'glutmax')]
    return m, j, dn, up
def potisak_nogu():
    return [('ag', 'kvad', ('ITE', 'koči fleksiju koljena'), ('ITK', 'ekstenzija koljena')),
            ('si', 'glutmax', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('si', 'addmag', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('st', 'glutmed', ('IM', 'drži koljena u liniji stopala'), ('IM', 'drži koljena u liniji stopala')),
            ('st', 'trbuh', ('IM', 'steže trup, zdjelica ostaje na sjedalu'), ('IM', 'steže trup, zdjelica ostaje na sjedalu')),
            ('an', 'iliopsoas', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Kuk', 'fleksija'), ('Koljeno', 'fleksija')], [('Kuk', 'ekstenzija'), ('Koljeno', 'ekstenzija')]], '↓ Spuštanje', '↑ Podizanje'
def ekstenzija_nogu():
    return [('ag', 'kvad', ('ITE', 'koči fleksiju koljena'), ('ITK', 'ekstenzija koljena')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('an', 'loza', ('–', 'opuštena'), ('–', 'opuštena'))], \
           [[('Koljeno', 'fleksija')], [('Koljeno', 'ekstenzija')]], '↓ Spuštanje', '↑ Podizanje'
def pregib_nogu(dn, up):
    return [('ag', 'loza', ('ITE', 'koči ekstenziju koljena'), ('ITK', 'fleksija koljena')),
            ('si', 'listovi', ('ITE', 'gastrocnemius koči ekstenziju koljena'), ('ITK', 'gastrocnemius pomaže fleksiji koljena')),
            ('st', 'trbuh', ('IM', 'steže trup, zdjelica ne odlazi s podloge'), ('IM', 'steže trup, zdjelica ne odlazi s podloge')),
            ('an', 'kvad', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Koljeno', 'ekstenzija')], [('Koljeno', 'fleksija')]], dn, up
def hiper_loza():
    return [('ag', 'loza', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('ag', 'glutmax', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('si', 'addmag', ('ITE', 'koči fleksiju kuka'), ('ITK', 'ekstenzija kuka')),
            ('st', 'erector', ('IM', 'drži leđa ravno'), ('IM', 'drži leđa ravno')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('an', 'iliopsoas', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Kuk', 'fleksija')], [('Kuk', 'ekstenzija')]], '↓ Spuštanje', '↑ Podizanje'
def listovi(st, nap):
    return [('ag', 'listovi', ('ITE', 'koči dorzalnu fleksiju'), ('ITK', 'plantarna fleksija' + nap))] + ([('st', st[0], ('IM', st[1]), ('IM', st[1]))] if st else []) + [
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('an', 'tibant', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Gležanj', 'dorzalna fleksija')], [('Gležanj', 'plantarna fleksija')]], '↓ Spuštanje', '↑ Podizanje'

PRE = dict(reg='prednja', regn='Prednja strana natkoljenice', ravan='sagitalna', os='frontalna (poprečna)')
STR = dict(reg='straznja', regn='Stražnja strana natkoljenice', ravan='sagitalna', os='frontalna (poprečna)')
POT = dict(reg='potkoljenica', regn='Potkoljenica', ravan='sagitalna', os='frontalna (poprečna)')
SJEDI_R = {'trup': -6, 'kuk': [0, .5, 0], 'noge': [-88, 2, 0]}
KAM_SJ_BOK = {'pos': [-2.3, 1.35, 1.6], 'look': [0, .62, .2], 'fov': 40}
RUKE_SJ = {'u': [-.25, -.95, .15], 'f': [-.05, -.3, .95]}
SJ_OPREMA = ['sjedalo']
LP_DIR = (0, .6, .8)
def lp_ik(side, dist):  # leg press: stopalo na pravcu pod 45° od kuka
    x = -.13 if side == 'd' else .13
    r = [[x, .55 + LP_DIR[1] * d, .05 + LP_DIR[2] * d] for d in dist]
    return r if len(r) > 1 else r[0]
VJ += [
 dict(slug='bugarski-iskorak-quad', br=1, naziv='Bugarski iskorak (quad fokus)', en='Bulgarian split squat, quad focus', **PRE,
      opis='Stražnje stopalo na klupi, bučice u rukama; trup uspravniji i koljeno prednje noge ide naprijed preko prstiju, tako da više radi kvadriceps.',
      tijelo={'trup': [4, 12], 'kuk': [[0, .8, .02], [0, .52, 0]], 'noge': {'d': {'ik': [-.1, .072, .26]}, 'l': {'ik': [.1, .47, -.58], 'stop': 72}}},
      ruke='visi', kam={'pos': [-2.5, 1.45, 2.1], 'look': [0, .72, .05], 'fov': 42}, oprema=[['klupa_iza', -.62], 'bucice'], sad=iskorak_quad()),
 dict(slug='leg-press', br=9, naziv='Leg press', en='45° leg press', **PRE,
      opis='Leđa na nagnutom naslonu, stopala na platformi u širini kukova; platforma se spušta dok koljena ne dođu oko 90°, zdjelica ostaje na sjedalu.',
      tijelo={'trup': -48, 'kuk': [0, .55, .05], 'noge': {'d': {'ik': lp_ik('d', [.78, .42]), 'stop': -127, 'pol': [0, 1, 0]}, 'l': {'ik': lp_ik('l', [.78, .42]), 'stop': -127, 'pol': [0, 1, 0]}}},
      ruke=RUKE_SJ, kam={'pos': [-2.9, 1.6, 1.0], 'look': [0, .72, .3], 'fov': 44},
      oprema=[['prikvaci', [[3, [0, 1.15, -.16], [.4, .85, .06]], [0, [.085, .0, .03], [.5, .03, .32], 'm']]], ['blok', [[.4, .06, .45, 0, .45, -.05, 0], [.08, .45, .08, 0, .22, -.05, 0, 'm']]]],
      sad=potisak_nogu()),
 dict(slug='hack-cucanj', br=10, naziv='Hack čučanj na spravi', en='hack squat machine', **PRE,
      opis='Leđa na naslonu koji klizi po kosim vodilicama, ramena ispod jastuka, stopala na platformi ispred tijela.',
      tijelo={'trup': -14, 'kuk': [[0, .86, 0], [0, .46, -.22]], 'noge': {'d': {'ik': [-.13, .1, .32], 'stop': -12}, 'l': {'ik': [.13, .1, .32], 'stop': -12}}},
      ruke={'u': [-.45, -.7, .55], 'f': [.15, .98, .1]}, kam={'pos': [-2.5, 1.45, 2.1], 'look': [0, .78, 0], 'fov': 42},
      oprema=[['prikvaci', [[3, [0, 1.15, -.17], [.42, .85, .06]], [3, [-.12, 1.47, -.06], [.1, .08, .2]], [3, [.12, 1.47, -.06], [.1, .08, .2]]]],
              ['blok', [[.5, .04, .36, 0, .05, .34, -12, 'm'], [.05, .05, 1.9, -.3, .9, -.15, 76, 'm'], [.05, .05, 1.9, .3, .9, -.15, 76, 'm']]]],
      sad=potisak_nogu()),
 dict(slug='nozna-ekstenzija', br=14, naziv='Nožna ekstenzija', en='leg extension', **PRE,
      opis='Sjedeći, leđa uz naslon, jastuk sprave na donjem dijelu potkoljenica; koljena se ispružaju do kraja, bez zamaha.',
      tijelo={**SJEDI_R, 'noge': [-88, [-86, 5], [-86, 5]]}, ruke=RUKE_SJ, kam=KAM_SJ_BOK,
      oprema=SJ_OPREMA + [['prikvaci', [[1, [0, .14, .07], [.4, .08, .08]]]]], sad=ekstenzija_nogu()),
 dict(slug='stiff-deadlift-smith', br=6, naziv='Stiff-leg deadlift na Smith spravi', en='Smith machine stiff-leg deadlift', **STR,
      opis='Šipka Smith sprave u rukama; koljena gotovo ispružena, pokret iz kuka, šipka ide ravno dolje po vodilicama.',
      tijelo={'trup': [4, 88], 'kuk': [[0, .875, 0], [0, .85, -.16]], 'noge': {'d': {'ik': [-.12, .072, 0]}, 'l': {'ik': [.12, .072, 0]}}},
      ruke='visi', kam={'pos': [-2.5, 1.45, 2.1], 'look': [0, .72, .05], 'fov': 42}, oprema=['sipka'], sad=hinge('gotovo ispruženo, miruje')),
 dict(slug='sjedeca-fleksija-nogu', br=12, naziv='Sjedeća fleksija nogu', en='seated leg curl', **STR,
      opis='Sjedeći, leđa uz naslon, jastuk iznad koljena drži bedra; jastuk iza gležnjeva gura se prema dolje i unatrag.',
      tijelo={**SJEDI_R, 'noge': [-88, [40, -82], [40, -82]]}, ruke=RUKE_SJ, kam=KAM_SJ_BOK,
      oprema=SJ_OPREMA + [['prikvaci', [[1, [0, .12, -.07], [.4, .08, .08]], [2, [0, .55, .08], [.4, .06, .14]]]]], sad=pregib_nogu('← Vraćanje', '→ Pregib')),
 dict(slug='lezeca-fleksija-nogu', br=13, naziv='Ležeća fleksija nogu', en='lying leg curl', **STR,
      opis='Ležeći na trbuhu, koljena tik iza ruba klupe, jastuk iza gležnjeva; pete se podižu prema stražnjici, kukovi ostaju na klupi.',
      tijelo={'trup': 90, 'kuk': [0, .62, 0], 'noge': [90, [195, 92], [195, 92]]},
      ruke={'u': [-.25, .9, .35], 'f': [-.02, .9, .45]}, kam={'pos': [-2.7, 1.8, .25], 'look': [0, .5, 0], 'fov': 46},
      oprema=[['blok', [[.36, .06, 1.25, 0, .5, .2, 0], [.08, .5, .08, 0, .25, .6, 0, 'm'], [.08, .5, .08, 0, .25, -.3, 0, 'm']]], ['prikvaci', [[1, [0, .12, -.08], [.4, .08, .08]]]]],
      sad=pregib_nogu('↓ Spuštanje', '↑ Podizanje')),
 dict(slug='hiperekstenzija-loza', br=22, naziv='Hiperekstenzija, stražnja loža fokus', en='45° back extension, hamstring focus', **STR,
      opis='Klupa za hiperekstenziju (45°), stopala ravno, leđa ravna cijelo vrijeme; pokret iz kuka, stražnja loža se jače isteže.',
      tijelo={'trup': [45, 130], 'kuk': [0, .98, 0], 'noge': {'d': {'a': [45, 45, 45]}, 'l': {'a': [45, 45, 45]}}},
      ruke={'u': [.35, -.4, .85], 'f': [.9, .35, .25]}, kam={'pos': [-2.5, 1.35, .7], 'look': [0, .72, -.15], 'fov': 40}, oprema=['hiper'], sad=hiper_loza()),
 dict(slug='podizanje-na-prste-sjedeci', br=18, naziv='Sjedeće podizanje na prste (opružene noge)', en='seated calf raise, straight legs', **POT,
      opis='Sjedeći, noge opružene, prsti na platformi; gura se samo iz gležnja. Kod ispruženog koljena jače radi gastrocnemius.',
      tijelo={'trup': -12, 'kuk': [0, .5, 0], 'noge': [-84, -84, [-48, -108]]}, ruke=RUKE_SJ, kam=KAM_SJ_BOK,
      oprema=SJ_OPREMA + [['prikvaci', [[0, [.085, .0, .1], [.5, .03, .18], 'm']]]], sad=listovi(('kvad', 'drži koljena ispružena'), '')),
 dict(slug='calf-press', br=19, naziv='Listovi na sjedećem leg pressu', en='calf press on leg press', **POT,
      opis='Na spravi za leg press, koljena gotovo ispružena, samo prsti na donjem rubu platforme; platforma se gura iz gležnja.',
      tijelo={'trup': -48, 'kuk': [0, .55, .05], 'noge': {'d': {'ik': lp_ik('d', [.79]), 'stop': [-92, -150], 'pol': [0, 1, 0]}, 'l': {'ik': lp_ik('l', [.79]), 'stop': [-92, -150], 'pol': [0, 1, 0]}}},
      ruke=RUKE_SJ, kam={'pos': [-2.9, 1.6, 1.0], 'look': [0, .72, .3], 'fov': 44},
      oprema=[['prikvaci', [[3, [0, 1.15, -.16], [.4, .85, .06]], [0, [.085, .0, .1], [.5, .03, .32], 'm']]], ['blok', [[.4, .06, .45, 0, .45, -.05, 0], [.08, .45, .08, 0, .22, -.05, 0, 'm']]]],
      sad=listovi(('kvad', 'drži koljena gotovo ispružena'), '')),
 dict(slug='sjedeca-sprava-listovi', br=20, naziv='Sjedeća sprava za listove', en='seated calf raise', **POT,
      opis='Sjedeći, koljena savijena pod 90°, jastuk sprave na bedrima; pete se spuštaju i podižu. Kod savijenog koljena više radi soleus.',
      tijelo={'trup': -2, 'kuk': [[0, .55, 0], [0, .5, 0]], 'noge': [-88, 2, [32, -22]]}, ruke={'u': [-.2, -.6, .78], 'f': [-.05, -.4, .92]}, kam=KAM_SJ_BOK,
      oprema=[['blok', [[.42, .07, .42, 0, .37, .1, 0], [.08, .36, .08, 0, .18, .1, 0, 'm'], [.42, .06, .16, 0, .05, .43, 0, 'm']]], ['prikvaci', [[2, [0, .5, .09], [.42, .07, .16]]]]],
      sad=listovi(None, ' (naglasak na soleus)')),
]


# ---------- Leđa ----------
MIS.update({
 'mdelt': (['Srednji dio deltoidnog mišića', 'm. deltoideus, pars acromialis', 'Deltoidni mišić, srednji dio'], '/acromial part of .*deltoid/i',
   {'pog': 'side', 'g': 'Ramena', 'f': ['Abdukcija ramena (odručenje)'], 'o': ['Prednji dio deltoidnog mišića', 'Stražnji dio deltoidnog mišića', 'Rotacijska manšeta']}),
 'brahijalni': (['Nadlaktični i nadlaktično-palčani mišić', 'm. brachialis, m. brachioradialis', 'Fleksori lakta'], '/(^|\\s)brachialis|brachioradialis/i',
   {'pog': 'front', 'g': 'Nadlaktica', 'dl': 'Mišići', 'd': ['Nadlaktični mišić (m. brachialis), ispod bicepsa', 'Nadlaktično-palčani mišić (m. brachioradialis), na podlaktici'],
    'f': ['Fleksija lakta (u svakom položaju podlaktice)', 'Brachioradialis najjače radi kod neutralnog (hammer) hvata'], 'o': ['Dvoglavi mišić nadlaktice (m. biceps brachii)']}),
})
def povlacenje(sirok):
    rame = ('abdukcija', 'adukcija') if sirok else ('fleksija', 'ekstenzija')
    return [('ag', 'latiss', ('ITE', f'koči {rame[0]}u ramena'), ('ITK', f'{rame[1]} ramena')),
            ('si', 'biceps', ('ITE', 'koči ekstenziju lakta'), ('ITK', 'fleksija lakta')),
            ('si', 'brahijalni', ('ITE', 'koči ekstenziju lakta'), ('ITK', 'fleksija lakta')),
            ('si', 'lopatice', ('ITE', 'koče elevaciju lopatica'), ('ITK', 'depresija i retrakcija lopatica')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('st', 'erector', ('IM', 'drži trup uspravno'), ('IM', 'drži trup uspravno')),
            ('an', 'mdelt' if sirok else 'pdelt', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Rame', rame[0]), ('Lakat', 'ekstenzija')], [('Rame', rame[1]), ('Lakat', 'fleksija')]], '↑ Vraćanje', '↓ Povlačenje'
def veslanje(dn='← Vraćanje', up='→ Povlačenje', sirok=False, trbuh='steže trup'):
    rame = ('horizontalna adukcija', 'horizontalna abdukcija') if sirok else ('fleksija', 'ekstenzija')
    return [('ag', 'latiss', ('ITE', 'koči ' + ('pomicanje ruku naprijed' if sirok else 'fleksiju ramena')), ('ITK', ('pomaže ' if sirok else '') + 'ekstenzij' + ('i' if sirok else 'a') + ' ramena')),
            ('ag', 'lopatice', ('ITE', 'koče protrakciju lopatica'), ('ITK', 'retrakcija lopatica')),
            ('si', 'sdelt', ('ITE', 'koči ' + rame[0] + ('u' if not sirok else '')), ('ITK', rame[1] + ' ramena')),
            ('si', 'biceps', ('ITE', 'koči ekstenziju lakta'), ('ITK', 'fleksija lakta')),
            ('st', 'erector', ('IM', 'drži leđa ravno'), ('IM', 'drži leđa ravno')),
            ('st', 'trbuh', ('IM', trbuh), ('IM', trbuh)),
            ('an', 'prsni', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Rame', rame[0]), ('Lakat', 'ekstenzija'), ('Lopatica', 'protrakcija')], [('Rame', rame[1]), ('Lakat', 'fleksija'), ('Lopatica', 'retrakcija')]], dn, up
def zgibovi():
    m, j, dn, up = povlacenje(False)
    return [x for x in m if x[1] != 'erector'], j, '↓ Spuštanje', '↑ Podizanje'

LED = dict(reg='ledja', regn='Leđa')
SAG = dict(ravan='sagitalna', os='frontalna (poprečna)')
FRO = dict(ravan='frontalna', os='sagitalna')
LP_TIJELO = {'trup': -4, 'kuk': [0, .5, 0], 'noge': [-84, 4, 0]}
LP_OPREMA = ['blok', [[.42, .07, .42, 0, .4, .02, 0], [.08, .38, .08, 0, .19, .02, 0, 'm'], [.5, .07, .12, 0, .66, .3, 0], [.1, 2.4, .1, 0, 1.2, -.4, 0, 'm'], [.1, .1, .55, 0, 2.36, -.15, 0, 'm']]]
KAM_LP = {'pos': [-2.1, 1.75, 1.9], 'look': [0, 1.25, 0], 'fov': 42}
def lp(bar, sajla=True):
    return [LP_OPREMA, ['sipka_ruke', bar]] + ([['sajla_ruke', {'p': [0, 2.32, .1]}]] if sajla else [])
VESL_TIJELO = {'trup': [0, 22], 'kuk': [0, .42, 0], 'noge': {'d': {'ik': [-.13, .3, .74], 'stop': -62}, 'l': {'ik': [.13, .3, .74], 'stop': -62}}}
VESL_OPREMA = [['blok', [[.36, .06, 1.0, 0, .33, -.15, 0], [.08, .3, .08, 0, .15, -.15, 0, 'm'], [.5, .42, .05, 0, .26, .84, 0, 'm']]], ['sajla_ruke', {'p': [0, .42, 1.2]}]]
KAM_VESL = {'pos': [-2.4, 1.5, 1.4], 'look': [0, .65, .3], 'fov': 44}
VJ += [
 dict(slug='lat-iza-glave', br=23, naziv='Lat povlačenje širokim hvatom iza glave', en='behind-the-neck lat pulldown', **LED, **FRO,
      opis='Sjedeći, bedra ispod jastuka, široki hvat; šipka se povlači iza glave do vrata. Traži dobru pokretljivost ramena; mnogi treneri radije biraju povlačenje ispred glave.',
      tijelo=LP_TIJELO, ruke={'u': [[-.85, -.4, -.32], [-.45, .89, -.05]], 'f': [[.05, .95, -.3], [-.15, .99, -.05]]}, kam=KAM_LP, oprema=lp(1.0), sad=povlacenje(True)),
 dict(slug='lat-neutralni-hvat', br=24, naziv='Lat povlačenje neutralnim hvatom', en='neutral-grip lat pulldown', **LED, **SAG,
      opis='Sjedeći, bedra ispod jastuka, uska ručka s dlanovima okrenutima jedan prema drugome; laktovi idu dolje uz tijelo prema kukovima.',
      tijelo=LP_TIJELO, ruke={'u': [[-.3, -.8, .5], [-.1, .98, .15]], 'f': [[.08, .9, .4], [-.03, .99, .12]]}, kam=KAM_LP, oprema=lp(.22), sad=povlacenje(False)),
 dict(slug='lat-pothvat', br=25, naziv='Lat povlačenje pothvatom', en='underhand (supinated) lat pulldown', **LED, **SAG,
      opis='Sjedeći, hvat u širini ramena s dlanovima prema sebi (supinirani hvat); biceps radi više nego kod širokog hvata.',
      tijelo=LP_TIJELO, ruke={'u': [[-.4, -.78, .45], [-.18, .97, .15]], 'f': [[.05, .92, .35], [-.08, .99, .1]]}, kam=KAM_LP, oprema=lp(.6), sad=povlacenje(False)),
 dict(slug='chest-supported-row', br=26, naziv='Chest-supported row', en='chest-supported machine row', **LED, **SAG,
      opis='Sjedeći, prsa naslonjena na jastuk sprave; ručke se povlače unatrag dok se lopatice ne skupe, trup se ne pomiče.',
      tijelo={'trup': 12, 'kuk': [0, .5, 0], 'noge': [-82, 2, 0]}, ruke={'u': [[-.4, -.5, -.75], [-.1, -.15, .98]], 'f': [[.04, -.1, .99], [-.03, -.1, .99]]},
      kam={'pos': [-2.4, 1.5, 1.6], 'look': [0, .85, .25], 'fov': 44},
      oprema=[['blok', [[.42, .07, .42, 0, .4, .02, 0], [.08, .38, .08, 0, .19, .02, 0, 'm'], [.08, 1.3, .08, 0, .65, .72, 0, 'm']]], ['prikvaci', [[3, [0, 1.2, .2], [.36, .45, .07]]]], ['poluge', [-.32, .95, 1.05]]],
      sad=veslanje()),
 dict(slug='high-row', br=27, naziv='High Row / Lat pulldown na spravi', en='high row machine', **LED, **SAG,
      opis='Sjedeći, bedra ispod jastuka; ručke se povlače odozgo-naprijed prema dolje i unatrag, svaka ruka na svojoj poluzi.',
      tijelo=LP_TIJELO, ruke={'u': [[-.35, -.75, -.55], [-.25, .75, .6]], 'f': [[.05, .75, .65], [-.1, .8, .6]]}, kam=KAM_LP,
      oprema=[LP_OPREMA, ['poluge', [-.45, 2.05, .65]]], sad=povlacenje(False)),
 dict(slug='veslanje-uski-hvat', br=28, naziv='Veslanje na donjoj koloturi, uski hvat', en='seated cable row, V-handle', **LED, **SAG,
      opis='Sjedeći, stopala na osloncu, koljena blago savijena; V-ručka se povlači prema trbuhu, trup ostaje gotovo uspravan.',
      tijelo=VESL_TIJELO, ruke={'u': [[-.25, -.55, -.8], [-.05, -.15, .99]], 'f': [[.08, -.05, .99], [-.02, -.1, .99]]}, kam=KAM_VESL,
      oprema=VESL_OPREMA + [['sipka_ruke', .14]], sad=veslanje()),
 dict(slug='veslanje-siroki-hvat', br=29, naziv='Veslanje na donjoj koloturi, široki hvat', en='seated cable row, wide bar', **LED, ravan='transverzalna', os='longitudinalna (uzdužna)',
      opis='Sjedeći, široka šipka; laktovi idu u stranu i unatrag, pa jače rade stražnji deltoid i mišići između lopatica.',
      tijelo=VESL_TIJELO, ruke={'u': [[-.75, -.35, -.55], [-.25, -.15, .96]], 'f': [[0, -.05, 1], [-.05, -.1, .99]]}, kam=KAM_VESL,
      oprema=VESL_OPREMA + [['sipka_ruke', .9]], sad=veslanje(sirok=True)),
 dict(slug='jednorucno-veslanje', br=30, naziv='Jednoručno veslanje s bučicom na klupi', en='one-arm dumbbell row', **LED, **SAG,
      opis='Lijevo koljeno i lijeva ruka na klupi, desno stopalo na podu, leđa ravna i paralelna s podom; bučica se povlači prema kuku.',
      tijelo={'trup': 80, 'kuk': [0, .92, 0], 'noge': {'d': {'ik': [-.28, .072, -.05]}, 'l': {'a': [0, 92, 92]}}},
      ruke={'d': {'u': [[-.2, -.35, -.92], [-.05, -.17, .98]], 'f': [[-.02, -.17, .98], [-.02, -.17, .98]]}, 'l': {'u': [-.05, -.12, .99], 'f': [-.03, -.1, .99]}},
      kam={'pos': [-2.4, 1.6, 1.0], 'look': [0, .7, .1], 'fov': 44},
      oprema=[['blok', [[.36, .45, 1.15, .16, .225, 0, 0]]], ['bucice', 'd']], sad=veslanje('↓ Spuštanje', '↑ Podizanje', trbuh='steže trup, ne dopušta rotaciju')),
 dict(slug='veslanje-kosa-klupa', br=31, naziv='Veslanje s bučicom na kosoj klupi', en='incline chest-supported dumbbell row', **LED, **SAG,
      opis='Prsa na kosoj klupi (oko 45°), stopala na podu; obje bučice se povlače prema kukovima, trup ostaje na klupi.',
      tijelo={'trup': 45, 'kuk': [0, .62, -.1], 'noge': {'d': {'ik': [-.13, .072, -.72]}, 'l': {'ik': [.13, .072, -.72]}}},
      ruke={'u': [[-.3, -.62, -.72], [-.1, -.7, .7]], 'f': [[-.03, -.7, .71], [-.03, -.7, .71]]}, kam={'pos': [-2.4, 1.5, 1.4], 'look': [0, .7, 0], 'fov': 44},
      oprema=[['prikvaci', [[3, [0, 1.15, .19], [.36, .85, .06]]]], ['blok', [[.08, .75, .08, 0, .37, .0, 0, 'm'], [.4, .05, .7, 0, .02, -.1, 0, 'm']]], 'bucice'],
      sad=veslanje('↓ Spuštanje', '↑ Podizanje')),
 dict(slug='zgibovi-neutralni', br=32, naziv='Zgibovi, neutralni hvat', en='neutral-grip pull-up', **LED, **SAG,
      opis='Viseći na ručkama s dlanovima jedan prema drugome; tijelo se podiže dok brada ne prijeđe ručke, bez ljuljanja.',
      tijelo={'trup': 3, 'kuk': [0, .885, 0], 'noge': [-25, 55, 40], 'drzi': [0, 2.12, .05]},
      ruke={'u': [[-.3, -.8, .5], [-.12, .98, .12]], 'f': [[.08, .9, .4], [-.05, .99, .08]]}, kam={'pos': [-2.4, 1.75, 2.1], 'look': [0, 1.5, 0], 'fov': 44},
      oprema=[['blok', [[1.3, .04, .04, 0, 2.16, .05, 0, 'm'], [.06, 2.3, .06, -.65, 1.15, .05, 0, 'm'], [.06, 2.3, .06, .65, 1.15, .05, 0, 'm']]]], sad=zgibovi()),
]


# ---------- Ramena ----------
MIS.update({
 'trapez': (['Trapezasti mišić', 'm. trapezius', 'Trapezasti mišić'], '/trapezius/i',
   {'pog': 'back', 'g': 'Leđa', 'dl': 'Dijelovi', 'd': ['Gornji (silazni) dio', 'Srednji (poprečni) dio', 'Donji (uzlazni) dio'],
    'f': ['Gornji dio: elevacija i rotacija lopatice prema gore (pomaže podizanju ruke iznad glave)', 'Srednji dio: retrakcija lopatica'], 'o': ['Rombasti mišići (mm. rhomboidei)']}),
})
def potisak_ramena():
    return [('ag', 'pdelt', ('ITE', 'koči spuštanje'), ('ITK', 'fleksija i abdukcija ramena')),
            ('ag', 'mdelt', ('ITE', 'koči spuštanje'), ('ITK', 'abdukcija ramena')),
            ('si', 'triceps', ('ITE', 'koči fleksiju lakta'), ('ITK', 'ekstenzija lakta')),
            ('si', 'trapez', ('ITE', 'koči rotaciju lopatice prema dolje'), ('ITK', 'gornji dio rotira lopaticu prema gore')),
            ('st', 'manseta', ('IM', 'centrira glavu nadlaktične kosti'), ('IM', 'centrira glavu nadlaktične kosti')),
            ('st', 'trbuh', ('IM', 'steže trup, leđa uz naslon'), ('IM', 'steže trup, leđa uz naslon')),
            ('an', 'latiss', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Rame', 'adukcija'), ('Lakat', 'fleksija')], [('Rame', 'abdukcija'), ('Lakat', 'ekstenzija')]], '↓ Spuštanje', '↑ Podizanje'
def straznje_rame(st_trup='drži trup mirno'):
    return [('ag', 'sdelt', ('ITE', 'koči horizontalnu adukciju'), ('ITK', 'horizontalna abdukcija ramena')),
            ('si', 'lopatice', ('ITE', 'koče protrakciju lopatica'), ('ITK', 'retrakcija lopatica')),
            ('si', 'manseta', ('ITE', 'koči unutarnju rotaciju'), ('ITK', 'podgrebeni i mali obli: vanjska rotacija')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('st', 'erector', ('IM', st_trup), ('IM', st_trup)),
            ('an', 'prsni', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Rame', 'horizontalna adukcija'), ('Lopatica', 'protrakcija')], [('Rame', 'horizontalna abdukcija'), ('Lopatica', 'retrakcija')]], '← Vraćanje', '→ Otvaranje'
def odrucenje():
    return [('ag', 'mdelt', ('ITE', 'koči adukciju'), ('ITK', 'abdukcija ramena')),
            ('si', 'pdelt', ('ITE', 'koči spuštanje'), ('ITK', 'pomaže abdukciji')),
            ('si', 'trapez', ('ITE', 'koči rotaciju lopatice prema dolje'), ('ITK', 'gornji dio rotira lopaticu prema gore')),
            ('si', 'manseta', ('ITE', 'nadgrebeni koči adukciju'), ('ITK', 'nadgrebeni pokreće početak abdukcije')),
            ('st', 'trbuh', ('IM', 'steže trup, bez zamaha'), ('IM', 'steže trup, bez zamaha')),
            ('an', 'latiss', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Rame', 'adukcija')], [('Rame', 'abdukcija')]], '↓ Spuštanje', '↑ Podizanje'

RAM = dict(reg='ramena', regn='Ramena')
TRA = dict(ravan='transverzalna (horizontalna)', os='longitudinalna (uzdužna)')
KAM_RS = {'pos': [-2.1, 1.65, 2.1], 'look': [0, 1.05, 0], 'fov': 42}
KAM_RST = {'pos': [-2.2, 1.65, 2.6], 'look': [0, 1.15, 0], 'fov': 42}
KAM_STRAGA = {'pos': [-2.1, 1.75, -2.0], 'look': [0, 1.1, 0], 'fov': 42}
SJ_RAV = {'trup': -4, 'kuk': [0, .5, 0], 'noge': [-85, 5, 0]}
STOJ = {'trup': 6, 'kuk': [0, .885, 0], 'noge': {'d': {'ik': [-.13, .072, .02]}, 'l': {'ik': [.13, .072, .02]}}}
RP_ruke = {'u': [[-.98, -.05, -.15], [.12, -.05, .99]], 'f': [[-.95, -.05, .25], [.3, -.05, .95]]}
TORANJ = lambda x: [.1, 2.0, .1, x, 1.0, .35, 0, 'm']
VJ += [
 dict(slug='shoulder-press-smith', br=33, naziv='Sjedeći shoulder press na Smith spravi', en='seated Smith machine shoulder press', **RAM, **FRO,
      opis='Sjedeći, leđa uz uspravni naslon; šipka Smith sprave ide od visine brade do iznad glave, laktovi blago ispred tijela.',
      tijelo=SJ_RAV, ruke={'u': [[-.2, .98, .05], [-.9, -.15, .25]], 'f': [[-.05, .99, .05], [-.03, .99, .12]]}, kam=KAM_RS, oprema=['sjedalo', 'sipka'], sad=potisak_ramena()),
 dict(slug='potisak-ramena-sprava', br=34, naziv='Potisak za ramena na spravi', en='machine shoulder press', **RAM, **FRO,
      opis='Sjedeći, leđa uz naslon, ručke u visini ramena; potisak prema gore dok se laktovi gotovo ne ispruže.',
      tijelo=SJ_RAV, ruke={'u': [[-.2, .98, .05], [-.9, -.15, .25]], 'f': [[-.05, .99, .05], [-.03, .99, .12]]}, kam=KAM_RS, oprema=['sjedalo', ['poluge', [-.55, 1.2, -.42]]], sad=potisak_ramena()),
 dict(slug='reverse-pec-deck', br=35, naziv='Reverse Pec Deck', en='reverse pec deck (rear delt)', **RAM, **TRA,
      opis='Sjedeći licem prema spravi, prsa na jastuku; ruke ispružene ispred tijela otvaraju se u stranu do linije ramena.',
      tijelo={'trup': 4, 'kuk': [0, .5, 0], 'noge': [-85, 5, 0]}, ruke=RP_ruke, kam=KAM_STRAGA,
      oprema=[['blok', [[.42, .07, .42, 0, .4, .02, 0], [.08, .38, .08, 0, .19, .02, 0, 'm'], [.08, 1.7, .08, 0, .85, .5, 0, 'm']]], ['prikvaci', [[3, [0, 1.2, .2], [.36, .45, .07]]]], ['poluge', [-.16, 1.62, .4]]],
      sad=straznje_rame()),
 dict(slug='reverse-fly-cross', br=36, naziv='Zadnje rame na cross spravi (reverse fly)', en='cable reverse fly', **RAM, **TRA,
      opis='Stojeći između dviju sajli u visini ramena, sajle prekrižene (desna ruka drži lijevu sajlu); ruke se otvaraju u stranu i unatrag.',
      tijelo=STOJ, ruke=RP_ruke, kam=KAM_STRAGA,
      oprema=[['blok', [TORANJ(.98), TORANJ(-.98)]], ['sajla_ruke', {'p': [.95, 1.42, .35], 'kome': 'd'}], ['sajla_ruke', {'p': [-.95, 1.42, .35], 'kome': 'l'}]], sad=straznje_rame('drži trup uspravno')),
 dict(slug='jednorucno-zadnje-rame', br=37, naziv='Jednoručno zadnje rame na cross spravi', en='single-arm cable reverse fly', **RAM, **TRA,
      opis='Stojeći bočno do sprave, desna ruka drži sajlu s lijeve strane u visini ramena i otvara se u stranu; trup se ne okreće.',
      tijelo=STOJ, ruke={'d': RP_ruke, 'l': {'u': [-.35, -.9, .1], 'f': [.65, .3, .7]}}, kam=KAM_STRAGA,
      oprema=[['blok', [TORANJ(.98)]], ['sajla_ruke', {'p': [.95, 1.42, .35], 'kome': 'd'}]], sad=straznje_rame('drži trup uspravno, bez okretanja')),
 dict(slug='odrucenje-sajla', br=38, naziv='Jednoručno lateralno odručenje na sajli', en='single-arm cable lateral raise', **RAM, **FRO,
      opis='Stojeći bočno do sprave, sajla s donje kolotura ide ispred tijela do desne ruke; ruka se podiže u stranu do visine ramena.',
      tijelo=STOJ, ruke={'d': {'u': [[-.99, .05, .1], [.2, -.97, .15]], 'f': [[-.98, .08, .15], [.25, -.95, .18]]}, 'l': {'u': [-.92, -.35, .1], 'f': [-.9, -.3, .2]}}, kam=KAM_RST,
      oprema=[['blok', [[.1, 1.9, .1, .62, .95, .1, 0, 'm']]], ['sajla_ruke', {'p': [.5, .12, .12], 'kome': 'd'}]], sad=odrucenje()),
 dict(slug='lateralno-bucice-sjedeci', br=39, naziv='Lateralno podizanje bučica (sjedeći)', en='seated dumbbell lateral raise', **RAM, **FRO,
      opis='Sjedeći na rubu klupe, leđa ravna; bučice se podižu u stranu do visine ramena, laktovi blago savijeni.',
      tijelo={'trup': 2, 'kuk': [0, .5, 0], 'noge': [-85, 5, 0]}, ruke={'u': [[-.99, .05, .08], [-.15, -.98, .12]], 'f': [[-.98, .05, .15], [-.12, -.98, .15]]}, kam=KAM_RS,
      oprema=[['blok', [[.4, .07, .6, 0, .4, -.05, 0], [.08, .38, .08, 0, .19, -.05, 0, 'm']]], 'bucice'], sad=odrucenje()),
 dict(slug='bocno-odrucenje-sprava', br=40, naziv='Sjedeće bočno odručenje na spravi', en='machine lateral raise', **RAM, **FRO,
      opis='Sjedeći u spravi, jastuci na vanjskoj strani nadlaktica, laktovi savijeni; nadlaktice se podižu u stranu do visine ramena.',
      tijelo=SJ_RAV, ruke={'u': [[-.99, .05, .08], [-.15, -.98, .12]], 'f': [[-.3, .05, .95], [-.05, -.2, .98]]}, kam=KAM_RS,
      oprema=['sjedalo', ['prikvaci', [[4, [-.245, 1.22, 0], [.06, .16, .14]], [6, [.245, 1.22, 0], [.06, .16, .14]]]]], sad=odrucenje()),
]


# ---------- Nadlaktica ----------
def triceps_ekst(dn, up, nap=''):
    return [('ag', 'triceps', ('ITE', 'koči fleksiju lakta'), ('ITK', 'ekstenzija lakta' + nap)),
            ('st', 'latiss', ('IM', 'drži nadlakticu mirno uz tijelo'), ('IM', 'drži nadlakticu mirno uz tijelo')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('an', 'biceps', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Lakat', 'fleksija')], [('Lakat', 'ekstenzija')]], dn, up
def pregib(hammer=False):
    a = ('brahijalni', 'biceps') if hammer else ('biceps', 'brahijalni')
    return [('ag', a[0], ('ITE', 'koči ekstenziju lakta'), ('ITK', 'fleksija lakta' + (' (neutralni hvat)' if hammer else ''))),
            ('si', a[1], ('ITE', 'koči ekstenziju lakta'), ('ITK', 'pomaže fleksiji lakta')),
            ('st', 'pdelt', ('IM', 'drži nadlakticu mirno'), ('IM', 'drži nadlakticu mirno')),
            ('st', 'trbuh', ('IM', 'steže trup'), ('IM', 'steže trup')),
            ('an', 'triceps', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Lakat', 'ekstenzija')], [('Lakat', 'fleksija')]], '↓ Spuštanje', '↑ Podizanje'
KAM_RUKE = {'pos': [-1.9, 1.6, 2.0], 'look': [0, 1.08, .15], 'fov': 38}
NAD = dict(reg='nadlaktica', regn='Nadlaktica', ravan='sagitalna', os='frontalna (poprečna)')
STOJ10 = {**STOJ, 'trup': 10}
PUSH_OPREMA = [['blok', [[.12, 2.3, .12, 0, 1.15, .6, 0, 'm']]]]
PROPOV = lambda strane: ['prikvaci', [[4, [-.2, 1.22, -.07], [.2, .32, .05]]] + ([[6, [.2, 1.22, -.07], [.2, .32, .05]]] if strane == 2 else [])]
VJ += [
 dict(slug='triceps-pushdown-sipka', br=50, naziv='Triceps pushdown (ravna šipka)', en='triceps pushdown, straight bar', **NAD,
      opis='Stojeći ispred gornje kolotura, laktovi uz tijelo i mirni; šipka se gura prema dolje do ispruženih laktova.',
      tijelo=STOJ10, ruke={'u': [-.12, -.97, .15], 'f': [[-.05, -.99, .12], [-.05, .4, .92]]}, kam=KAM_RUKE,
      oprema=PUSH_OPREMA + [['sipka_ruke', .45], ['sajla_ruke', {'p': [0, 2.15, .5]}]], sad=triceps_ekst('↑ Vraćanje', '↓ Potisak')),
 dict(slug='triceps-pushdown-konop', br=51, naziv='Triceps pushdown (konop)', en='triceps pushdown, rope', **NAD,
      opis='Kao pushdown sa šipkom, ali s konopom: na dnu se krajevi konopa razvlače u stranu, pa se lakat ispruži do kraja.',
      tijelo=STOJ10, ruke={'u': [-.12, -.97, .15], 'f': [[-.35, -.93, .1], [-.03, .4, .92]]}, kam=KAM_RUKE,
      oprema=PUSH_OPREMA + [['sajla_ruke', {'p': [0, 2.15, .5], 'kome': 'obje'}]], sad=triceps_ekst('↑ Vraćanje', '↓ Potisak')),
 dict(slug='triceps-iznad-glave', br=52, naziv='Triceps ekstenzija iznad glave (sajla)', en='overhead cable triceps extension', **NAD,
      opis='Leđima okrenut kolotura, trup nagnut naprijed, nadlaktice uz glavu; podlaktice se ispružaju naprijed. Duga glava tricepsa je ovdje najviše istegnuta.',
      tijelo={**STOJ, 'trup': 25, 'noge': {'d': {'ik': [-.13, .072, .25]}, 'l': {'ik': [.13, .072, -.2]}}}, ruke={'u': [-.12, .93, .35], 'f': [[-.05, .93, .37], [-.03, -.55, -.83]]},
      kam={'pos': [-2.5, 1.6, .9], 'look': [0, 1.2, 0], 'fov': 42}, oprema=[['blok', [[.12, 2.3, .12, 0, 1.15, -.85, 0, 'm']]], ['sajla_ruke', {'p': [0, 1.15, -.78], 'kome': 'obje'}]],
      sad=triceps_ekst('← Vraćanje', '→ Potisak', ' (duga glava istegnuta)')),
 dict(slug='incline-curl', br=53, naziv='Biceps pregib bučicama na kosoj klupi', en='incline dumbbell curl', **NAD,
      opis='Ležeći na kosoj klupi (oko 45°), ruke vise iza linije trupa; pregib bez pomicanja nadlaktica. Biceps je na početku pokreta jače istegnut.',
      tijelo={'trup': -45, 'kuk': [0, .53, .3], 'noge': [-82, 8, 0]}, ruke={'u': [-.12, -.7, -.7], 'f': [[-.05, .3, .95], [-.12, -.7, -.7]]}, kam=KAM_KOSO, oprema=['klupa', 'bucice'], sad=pregib()),
 dict(slug='preacher-curl-jednorucni', br=54, naziv='Jednoručni biceps pregib na klupi (preacher curl)', en='single-arm preacher curl', **NAD,
      opis='Stražnja strana nadlaktice na kosom jastuku Scottove klupe; bučica se podiže bez odizanja lakta od jastuka.',
      tijelo={**STOJ, 'trup': 15}, ruke={'d': {'u': [-.12, -.5, .86], 'f': [[-.05, .8, .6], [-.1, -.55, .83]]}, 'l': {'u': [-.1, -.45, .89], 'f': [.4, -.2, .9]}}, kam=KAM_RUKE,
      oprema=[PROPOV(1), ['blok', [[.08, .95, .08, -.1, .47, .45, 0, 'm']]], ['bucice', 'd']], sad=pregib()),
 dict(slug='preacher-curl-ez', br=55, naziv='Biceps pregib EZ šipkom na Scottovoj klupi', en='EZ-bar preacher curl', **NAD,
      opis='Obje nadlaktice na kosom jastuku Scottove klupe, EZ šipka u rukama; pregib bez odizanja laktova.',
      tijelo={**STOJ, 'trup': 15}, ruke={'u': [-.12, -.5, .86], 'f': [[-.05, .8, .6], [-.1, -.55, .83]]}, kam=KAM_RUKE,
      oprema=[PROPOV(2), ['blok', [[.08, .95, .08, 0, .47, .45, 0, 'm']]], ['sipka_ruke', .6]], sad=pregib()),
 dict(slug='hammer-curl-sjedeci', br=56, naziv='Sjedeći jednoručni hammer pregib s bučicom', en='seated one-arm hammer curl', **NAD,
      opis='Sjedeći na klupi, dlan okrenut prema tijelu (neutralni hvat); pregib bez zamaha. Najjače radi brachioradialis s brachialisom.',
      tijelo={'trup': 2, 'kuk': [0, .5, 0], 'noge': [-85, 5, 0]}, ruke={'d': {'u': [-.1, -.99, .05], 'f': [[-.05, .55, .83], [-.05, -.99, .08]]}, 'l': {'u': [-.1, -.95, .3], 'f': [-.05, -.35, .94]}},
      kam=KAM_RS, oprema=[['blok', [[.4, .07, .6, 0, .4, -.05, 0], [.08, .38, .08, 0, .19, -.05, 0, 'm']]], ['bucice', 'd']], sad=pregib(True)),
]
# ---------- Trbuh ----------
MIS.update({
 'rectus': (['Ravni trbušni mišić', 'm. rectus abdominis', 'Ravni trbušni mišić'], '/rectus abdominis/i',
   {'pog': 'front', 'g': 'Trbuh', 'f': ['Fleksija trupa (kralježnice)', 'Stražnji nagib zdjelice'], 'o': ['Vanjski i unutarnji kosi trbušni mišić', 'Poprečni trbušni mišić']}),
 'kosi': (['Kosi trbušni mišići', 'm. obliquus externus et internus abdominis', 'Vanjski i unutarnji kosi'], '/external oblique|internal oblique/i',
   {'pog': 'side', 'g': 'Trbuh', 'dl': 'Mišići', 'd': ['Vanjski kosi (m. obliquus externus abdominis)', 'Unutarnji kosi (m. obliquus internus abdominis)'], 'f': ['Rotacija i bočna fleksija trupa', 'Pomažu fleksiji trupa'], 'o': ['Ravni trbušni mišić', 'Poprečni trbušni mišić']}),
 'transv': (['Poprečni trbušni mišić', 'm. transversus abdominis', 'Poprečni trbušni mišić'], '/transversus abdominis/i',
   {'pog': 'side', 'g': 'Trbuh', 'f': ['Steže trbuh i stabilizira slabinski dio (izometrijski)'], 'o': ['Ravni trbušni mišić', 'Kosi trbušni mišići']}),
})
def trbuh_trup(st_kuk):
    return [('ag', 'rectus', ('ITE', 'koči ekstenziju trupa'), ('ITK', 'fleksija trupa')),
            ('si', 'kosi', ('ITE', 'koče ekstenziju trupa'), ('ITK', 'pomažu fleksiji trupa')),
            ('st', 'transv', ('IM', 'steže trbuh'), ('IM', 'steže trbuh')),
            ('st', 'iliopsoas', ('IM', st_kuk), ('IM', st_kuk)),
            ('an', 'erector', ('–', 'opušten'), ('–', 'opušten'))], \
           [[('Trup (kralježnica)', 'ekstenzija')], [('Trup (kralježnica)', 'fleksija')]], '↓ Spuštanje', '↑ Podizanje'
def trbuh_noge(koljeno=False, vup=False):
    m = [('ag', 'iliopsoas', ('ITE', 'koči ekstenziju kuka'), ('ITK', 'fleksija kuka')),
         ('ag', 'rectus', ('ITE', 'koči' + (' ekstenziju trupa' if vup else ' prednji nagib zdjelice')), ('ITK', 'fleksija trupa' if vup else 'stražnji nagib zdjelice na kraju pokreta')),
         ('si', 'kvad', ('ITE', 'rectus femoris koči ekstenziju kuka'), ('ITK', 'rectus femoris pomaže fleksiji kuka')),
         ('st' if not vup else 'si', 'kosi', ('IM' if not vup else 'ITE', 'steže trup' if not vup else 'koče ekstenziju trupa'), ('IM' if not vup else 'ITK', 'steže trup' if not vup else 'pomažu fleksiji trupa')),
         ('st', 'transv', ('IM', 'steže trbuh'), ('IM', 'steže trbuh')),
         ('an', 'erector' if vup else 'glutmax', ('–', 'opušten'), ('–', 'opušten'))]
    j = [[('Kuk', 'ekstenzija')], [('Kuk', 'fleksija')]]
    if vup: j = [[('Trup (kralježnica)', 'ekstenzija'), ('Kuk', 'ekstenzija')], [('Trup (kralježnica)', 'fleksija'), ('Kuk', 'fleksija')]]
    if koljeno: j = [[('Kuk', 'ekstenzija'), ('Koljeno', 'ekstenzija')], [('Kuk', 'fleksija'), ('Koljeno', 'fleksija')]]
    return m, j, '↓ Spuštanje', '↑ Podizanje'
TRB = dict(reg='trbuh', regn='Trbuh', ravan='sagitalna', os='frontalna (poprečna)')
KAM_TRB = {'pos': [-2.7, 1.4, .8], 'look': [0, .5, -.05], 'fov': 44}
VJ += [
 dict(slug='v-up', br=57, naziv='Sklopka za trbuh (V-up)', en='V-up / jackknife', **TRB,
      opis='Ležeći na leđima na podlozi; trup i opružene noge istovremeno se podižu i ruke dodiruju stopala. Na modelu se trup savija kao cjelina, u stvarnosti se kralježnica postupno zaobljuje.',
      tijelo={'trup': [-40, -90], 'kuk': [0, .13, 0], 'noge': [[-135, -90], [-135, -90], [-135, -90]]},
      ruke={'u': [[-.1, -.5, .86], [-.15, .99, 0]], 'f': [[-.05, -.5, .86], [-.1, .99, 0]]}, kam=KAM_TRB,
      oprema=[['blok', [[.6, .02, 1.9, 0, .01, -.1, 0]]]], sad=trbuh_noge(vup=True)),
 dict(slug='decline-crunch', br=58, naziv='Trbuh na kosoj klupi (decline crunch)', en='decline crunch', **TRB,
      opis='Ležeći na klupi nagnutoj glavom prema dolje, stopala zakvačena ispod valjka; trup se podiže savijanjem kralježnice. Na modelu se trup okreće kao cjelina.',
      tijelo={'trup': [-62, -112], 'kuk': [0, .55, 0], 'noge': [-125, -20, -20]}, ruke={'u': [-.35, .3, .88], 'f': [.85, .2, .45]}, kam=KAM_TRB,
      oprema=[['blok', [[.36, .06, 1.0, 0, .26, -.31, 158], [.08, .5, .08, 0, .25, .1, 0, 'm']]], ['prikvaci', [[1, [0, .12, .08], [.4, .08, .08]], [2, [0, .67, -.1], [.36, .4, .06]]]]],
      sad=trbuh_trup('drži kukove savijene')),
 dict(slug='decline-leg-raise', br=59, naziv='Podizanje nogu na kosoj klupi', en='decline leg raise', **TRB,
      opis='Ležeći na kosoj klupi glavom prema gore, ruke drže ručke iza glave; opružene noge se podižu do okomice, na kraju se zdjelica odiže od klupe.',
      tijelo={'trup': -70, 'kuk': [0, .7, 0], 'noge': [[-165, -70], [-165, -70], [-165, -70]]}, ruke={'u': [-.4, .9, -.15], 'f': [.2, .9, .3]}, kam=KAM_TRB,
      oprema=[['blok', [[.36, .06, 1.5, 0, .68, -.1, -160], [.08, .9, .08, 0, .45, -.6, 0, 'm'], [.08, .4, .08, 0, .2, .4, 0, 'm']]]], sad=trbuh_noge()),
 dict(slug='bench-knee-tuck', br=60, naziv='Sklopka na rubu klupe (bench knee tuck)', en='bench knee tuck', **TRB,
      opis='Sjedeći na rubu klupe, trup nagnut unatrag, ruke na klupi iza tijela; koljena se privlače prsima i ponovno ispružaju.',
      tijelo={'trup': [-22, -45], 'kuk': [0, .48, 0], 'noge': [[-150, -80], [-40, -82], [-40, -82]]}, ruke={'u': [-.25, -.9, -.35], 'f': [-.1, -.95, -.3]}, kam=KAM_TRB,
      oprema=[['blok', [[.4, .07, .7, 0, .4, -.25, 0], [.08, .38, .08, 0, .19, -.25, 0, 'm']]]], sad=trbuh_noge(koljeno=True)),
]

def js(o): return json.dumps(o, ensure_ascii=False)

ENGINE = r'''// Segmenti: 0/1/2 desno stopalo/potkoljenica/natkoljenica, 3 trup, 4/5 desna nadlaktica/podlaktica, 6/7 lijeva, 8/9/10 lijevo stopalo/potkoljenica/natkoljenica.
const NSEG=11;
function weights(x,y){const L=x<0?[0,1,2]:[8,9,10];
  if(y<.1)return[L[0],L[1],ss(.055,.1,y)];
  if(y<.5)return[L[1],L[2],ss(.42,.5,y)];
  return[L[2],3,ss(.84,.97,y)];
}
// Ruke: nadlaktica i podlaktica prepoznaju se po imenu; mišići preko lakta i ramena se blago miješaju.
const UPPER=/deltoid|biceps brachii|triceps brachii|(^|\s)brachialis|coracobrachialis/i;
const FORE=/brachioradialis|anconeus|supinator|pronator|carpi|palmaris longus|extensor (indicis|digiti)|abductor pollicis longus/i;
const UPPER_K=/humerus/i,FORE_K=/radius|ulna|scaphoid|lunate|triquetr|pisiform|trapezium|trapezoid|capitate|hamate|metacarpal|finger|thumb|hand/i;
function armW(n,x,y,bone){
  const U=x<0?4:6,F=U+1,ax=Math.abs(x);
  if(bone){if(UPPER_K.test(n))return[U,U,0];if(FORE_K.test(n)&&y>.55)return[F,F,0];return null}
  if(/deltoid/i.test(n))return[3,U,ss(.12,.19,ax)];
  if(/pectoralis major/i.test(n))return[3,U,ss(.13,.2,ax)*.9];
  if(/latissimus|teres major/i.test(n)&&y>1.12)return[3,U,ss(.14,.2,ax)*.8];
  if(UPPER.test(n)||FORE.test(n))return[U,F,1-ss(1.06,1.16,y)];
  return null;
}
// Postavke vježbe (položaj tijela, put ruku i nogu, kamera, oprema): tools/gen-vjezbe.py.
// Vrijednost [a,b] znači: a u položaju t=0, b u položaju t=1 (između se glatko mijenja).
const CFG=__CFG__;
const D=Math.PI/180;
const num=(p,t)=>Array.isArray(p)?p[0]+(p[1]-p[0])*t:p;
const vec=(p,t)=>Array.isArray(p[0])?V3(...p[0]).lerp(V3(...p[1]),t):V3(...p);
const H0=V3(0,.885,-.02),HR=V3(-.09,.885,-.02),KR=V3(-.09,.458,-.015),AR=V3(-.085,.072,-.02);
const mir=v=>V3(-v.x,v.y,v.z);
const qx=a=>new THREE.Quaternion().setFromAxisAngle(V3(1,0,0),a);
const qax=(ax,a)=>new THREE.Quaternion().setFromAxisAngle(ax==='y'?V3(0,1,0):V3(0,0,1),a);
const place=(q,rest,w)=>new THREE.Matrix4().makeTranslation(w.x,w.y,w.z).multiply(new THREE.Matrix4().makeRotationFromQuaternion(q)).multiply(new THREE.Matrix4().makeTranslation(-rest.x,-rest.y,-rest.z));
// Trup: nagib oko poprečne osi (0 uspravno, + naprijed, -90 leži na leđima), središte kuka u zadanoj točki.
const torso=t=>place(qx(num(CFG.trup,t)*D),H0,vec(CFG.kuk,t));
const restU=EL.clone().sub(SH).normalize(),restF=WR.clone().sub(EL).normalize();
function armMats(t,left,a){
  const m=v=>left?mir(v):v.clone(),s=m(SH),e=m(EL),R=CFG.ruke,sp=R==='visi'?R:(R.d?(left?R.l:R.d):R);let u,f;
  if(sp==='visi'){u=V3(-.1,-Math.cos(a),Math.sin(a)).normalize();f=V3(-.03,-Math.cos(a),Math.sin(a)+.1).normalize()}
  else{const L=p=>Array.isArray(p[0])?V3(...p[0]).normalize().lerp(V3(...p[1]).normalize(),t).normalize():V3(...p).normalize();u=L(sp.u);f=L(sp.f)}
  const du=m(u),df=m(f);
  const U=place(new THREE.Quaternion().setFromUnitVectors(m(restU),du),s,s);
  const e2=e.clone().applyMatrix4(U);
  const F=place(new THREE.Quaternion().setFromUnitVectors(m(restF),df),e,e2);
  return[U,F];
}
// Noga: zadani kutovi (natkoljenica, potkoljenica, stopalo u prostoru; + odmicanje) ili stopalo na mjestu (koljeno se izračuna).
function leg(t,side,Mt){
  const c=CFG.noge,s=side?c.l:c.d,mr=v=>side?mir(v):v.clone();
  const hR=mr(HR),kR=mr(KR),aR=mr(AR),P=hR.clone().applyMatrix4(Mt);let dT,dS,qF;
  if(s.ik){const A=vec(s.ik,t),a=.427,b=.386;const e=A.clone().sub(P);const d=Math.min(Math.max(e.length(),.05),a+b-.002);e.normalize();
    const ca=(a*a+d*d-b*b)/(2*a*d),sa=Math.sqrt(Math.max(0,1-ca*ca)),n=V3(...(s.pol||[0,0,1]));if(side)n.x=-n.x;
    const m=n.sub(e.clone().multiplyScalar(n.dot(e))).normalize();dT=e.clone().multiplyScalar(ca).add(m.multiplyScalar(sa));
    const K=P.clone().add(dT.clone().multiplyScalar(a));dS=A.clone().sub(K).normalize();qF=qx(num(s.stop||0,t)*D)}
  else{const qa=qax(s.os||'z',num(s.abd||0,t)*D*(side?1:-1)),dir=th=>V3(0,-Math.cos(th),-Math.sin(th)).applyQuaternion(qa);
    dT=dir(num(s.a[0],t)*D);dS=dir(num(s.a[1],t)*D);qF=qa.clone().multiply(qx(num(s.a[2],t)*D))}
  const MT=place(new THREE.Quaternion().setFromUnitVectors(kR.clone().sub(hR).normalize(),dT),hR,P);
  const MS=place(new THREE.Quaternion().setFromUnitVectors(aR.clone().sub(kR).normalize(),dS),kR,kR.clone().applyMatrix4(MT));
  const MF=place(qF,aR,aR.clone().applyMatrix4(MS));
  return[MF,MS,MT];
}
const G=torso(0);
const STAND=Array.from({length:NSEG},()=>new THREE.Matrix4());
function pose(t){
  const a=num(CFG.trup,t)*D,Mt=torso(t),[UR,FR]=armMats(t,false,a),[UL,FL]=armMats(t,true,a),R=leg(t,0,Mt),L=leg(t,1,Mt);
  let S=[R[0],R[1],R[2],Mt,Mt.clone().multiply(UR),Mt.clone().multiply(FR),Mt.clone().multiply(UL),Mt.clone().multiply(FL),L[0],L[1],L[2]];
  // Visi na šipci (zgibovi): cijelo tijelo se pomakne tako da šake ostanu na zadanoj točki.
  if(CFG.drzi){const g=GR.clone().applyMatrix4(S[5]).add(mir(GR).applyMatrix4(S[7])).multiplyScalar(.5),d=V3(...CFG.drzi).sub(g),T=new THREE.Matrix4().makeTranslation(d.x,d.y,d.z);S=S.map(M=>T.clone().multiply(M))}
  return S;
}
'''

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
    noge = v['tijelo']['noge']
    if isinstance(noge, list): noge = {'d': {'a': noge}, 'l': {'a': noge}}
    cfg = {'trup': v['tijelo']['trup'], 'kuk': v['tijelo']['kuk'], 'noge': noge, 'ruke': v['ruke'], 'kam': v['kam'], 'oprema': v['oprema'], 'drzi': v['tijelo'].get('drzi')}
    between('// Segmenti: 0 stopalo', 'const VERT=', ENGINE.replace('__CFG__', js(cfg)))
    sub('const VERT=`uniform mat4 uSeg[8];', 'const VERT=`uniform mat4 uSeg[11];')
    sub('<a class="nazad" id="nazad" href="../#prsa"><span aria-hidden="true">←</span> Prsa</a>',
        f'<a class="nazad" id="nazad" href="../#{v.get("reg","prsa")}"><span aria-hidden="true">←</span> {v.get("regn","Prsa")}</a>')
    between('  box(.3,.06,1.15,pad,0,.41,-.05);', '  // Brojevi na tijelu', OPREMA)
    sub("  camera.position.set(-1.85,1.85,-2.05);camera.lookAt(-.05,.62,.05);camera.fov=33*Math.max(1,.62/camera.aspect);camera.updateProjectionMatrix();\n"
        "  const g=GR.clone().applyMatrix4(segs[5]),g2=mir(GR).applyMatrix4(segs[7]);bells[0].position.copy(g);bells[1].position.copy(g2);",
        "  camera.position.set(...CFG.kam.pos);camera.lookAt(...CFG.kam.look);camera.fov=CFG.kam.fov*Math.max(1,.62/camera.aspect);camera.updateProjectionMatrix();\n"
        "  const g=GR.clone().applyMatrix4(segs[5]),g2=mir(GR).applyMatrix4(segs[7]);eqUpd.forEach(f=>f(g,g2,segs));")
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
OPREMA = r"""  const W=p=>V3(...p).applyMatrix4(G),A=num(CFG.trup,0)*D,mir3=p=>[-p[0],p[1],p[2]],S0=pose(0);
  const cyl=(r,mat)=>{const o=new THREE.Mesh(new THREE.CylinderGeometry(r,r,1,14),mat);scene.add(o);props.push(o);return o};
  const between=(o,a,b)=>{const d=b.clone().sub(a);o.position.copy(a).add(b).multiplyScalar(.5);o.scale.set(1,Math.max(d.length(),1e-4),1);o.quaternion.setFromUnitVectors(V3(0,1,0),d.normalize())};
  const post=(p,h)=>{box(.06,h,.06,metal,p.x,h/2,p.z);box(.36,.03,.06,metal,p.x,.015,p.z)};
  const floor=new THREE.Mesh(new THREE.CircleGeometry(1.3,64),new THREE.MeshBasicMaterial({color:0x6f86ff,transparent:true,opacity:.06}));floor.rotation.x=-Math.PI/2;floor.position.set(0,0,.1);scene.add(floor);props.push(floor);
  const hip=W([0,.885,-.02]);
  for(const e of CFG.oprema){const [k,arg]=Array.isArray(e)?e:[e];
    if(k==='klupa'){
      if(num(CFG.trup,0)<=-85){const b=box(.3,1.25,.06,pad,0,0,0);b.position.copy(W([0,1.05,-.16]));b.rotation.x=A;post(W([0,.6,-.16]),W([0,.6,-.16]).y-.03);post(W([0,1.5,-.16]),W([0,1.5,-.16]).y-.03)}
      else{const b=box(.3,.8,.06,pad,0,0,0);b.position.copy(W([0,1.3,-.16]));b.rotation.x=A;
        const st=box(.3,.06,.4,pad,hip.x,hip.y-.12,hip.z+.1);post(V3(0,0,hip.z+.1),hip.y-.15);
        const lo=W([0,1.0,-.2]);box(.06,.06,Math.abs(lo.z-hip.z),metal,0,.35,(lo.z+hip.z)/2);post(W([0,1.25,-.2]),W([0,1.25,-.2]).y-.05)}}
    if(k==='sjedalo'){const b=box(.32,.75,.07,pad,0,0,0);b.position.copy(W([0,1.2,-.17]));b.rotation.x=A;
      box(.34,.07,.42,pad,hip.x,hip.y-.12,hip.z+.1);post(V3(0,0,hip.z+.1),hip.y-.16);box(.08,1.6,.08,metal,0,.8,W([0,1.2,-.26]).z)}
    if(k==='bucice')for(let i=0;i<2;i++){if(arg==='d'&&i)continue;const g=new THREE.Group(),h=new THREE.Mesh(new THREE.CylinderGeometry(.014,.014,.16,16),metal);h.rotation.z=Math.PI/2;g.add(h);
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
    if(k==='sipka_slobodna'){const bar=cyl(.014,metal),pl=[0,1].map(()=>{const p=new THREE.Mesh(new THREE.CylinderGeometry(.22,.22,.05,28),plate);p.rotation.z=Math.PI/2;scene.add(p);props.push(p);return p});
      eqUpd.push((a,b)=>{const m=a.clone().add(b).multiplyScalar(.5);between(bar,V3(-.8,m.y,m.z),V3(.8,m.y,m.z));pl[0].position.set(-.66,m.y,m.z);pl[1].position.set(.66,m.y,m.z)})}
    if(k==='smith_ledja'){const bar=cyl(.014,metal),pl=[0,1].map(()=>{const p=new THREE.Mesh(new THREE.CylinderGeometry(.11,.11,.04,24),plate);p.rotation.z=Math.PI/2;scene.add(p);props.push(p);return p});
      const r=[cyl(.02,metal),cyl(.02,metal)];let z0=null;
      eqUpd.push((a,b,S)=>{const m=V3(0,1.43,-.13).applyMatrix4(S[3]);between(bar,V3(-.7,m.y,m.z),V3(.7,m.y,m.z));pl[0].position.set(-.6,m.y,m.z);pl[1].position.set(.6,m.y,m.z);
        if(z0===null)z0=m.z;r.forEach((o,i)=>between(o,V3(i?.68:-.68,0,z0),V3(i?.68:-.68,2.1,z0)))})}
    if(k==='klupa_iza'){box(.42,.42,.34,pad,0,.21,arg);post(V3(0,0,arg),.01)}
    if(k==='kickback'){const cp=box(.34,.42,.08,pad,0,0,0);cp.position.copy(W([0,1.2,.2]));cp.rotation.x=A;box(.08,cp.position.y,.08,metal,0,cp.position.y/2,cp.position.z+.12);
      const hd=box(.5,.03,.03,metal,0,0,0);hd.position.copy(W([0,1.0,.42]));
      const fp=box(.16,.03,.28,plate,0,0,0),rod=cyl(.02,metal),pv=V3(-.1,.62,-.05);
      eqUpd.push((a,b,S)=>{fp.position.copy(V3(-.085,.0,.04).applyMatrix4(S[0]));fp.quaternion.setFromRotationMatrix(S[0]);between(rod,pv,fp.position)})}
    if(k==='sajla_gleznja'){const p=V3(...arg),c=cyl(.004,new THREE.MeshBasicMaterial({color:0x9fb4ff,transparent:true,opacity:.7})),cf=cyl(.05,plate);
      box(.12,1.9,.12,metal,p.x,.95,p.z+.08);const pu=new THREE.Mesh(new THREE.CylinderGeometry(.045,.045,.03,20),plate);pu.rotation.z=Math.PI/2;pu.position.copy(p);scene.add(pu);props.push(pu);
      eqUpd.push((a,b,S)=>{const an=AR.clone().applyMatrix4(S[0]).add(V3(0,.04,0));between(c,p,an);between(cf,an.clone().add(V3(0,-.03,0)),an.clone().add(V3(0,.03,0)))})}
    if(k==='noge_jastuci'){for(let i=0;i<2;i++){const pd=box(.05,.17,.26,pad,0,0,0),rod=cyl(.018,metal),sx=(i?1:-1)*(arg==='van'?1:-1);
      eqUpd.push((a,b,S)=>{const kn=(i?mir(KR):KR.clone()).applyMatrix4(S[i?10:2]),th=(i?mir(HR):HR.clone()).applyMatrix4(S[i?10:2]);const mid=kn.clone().lerp(th,.25);
        const dir=kn.clone().sub(th).normalize(),side=V3(0,1,0).cross(dir).normalize().multiplyScalar(-sx*(i?-1:1));
        pd.position.copy(mid.clone().add(side.multiplyScalar(.09)));pd.rotation.y=Math.atan2(dir.x,dir.z);between(rod,pd.position,V3(pd.position.x*.4,.25,hip.z+.05))})}}
    if(k==='hiper'){const th=V3(-.09,.7,.1).applyMatrix4(S0[2]),an=AR.clone().applyMatrix4(S0[0]),la=num(CFG.noge.d.a[0],0)*D;
      const tp=box(.42,.1,.34,pad,0,th.y-.06,th.z+.02);tp.rotation.x=la;const fp=box(.4,.04,.14,plate,0,an.y-.08,an.z-.06);fp.rotation.x=la;
      between(cyl(.03,metal),V3(0,0,th.z),V3(0,th.y-.1,th.z));between(cyl(.03,metal),V3(0,0,an.z-.05),V3(0,an.y-.1,an.z-.05));box(.08,.04,Math.abs(an.z-th.z),metal,0,.02,(an.z+th.z)/2)}
    // Općeniti dijelovi: blokovi [š,v,d,x,y,z,nagib°,'m'=metal], jastuci pričvršćeni na dio tijela [segment,[točka],[š,v,d]],
    // šipka između šaka (duljina), sajla do šaka {p:kolotura, kome:'d'|'l'|'obje'|'sredina'}.
    if(k==='blok')for(const b of arg){const o=box(b[0],b[1],b[2],b[7]==='m'?metal:pad,b[3],b[4],b[5]);o.rotation.x=(b[6]||0)*D}
    if(k==='prikvaci')for(const b of arg){const o=box(b[2][0],b[2][1],b[2][2],b[3]==='m'?metal:pad,0,0,0);
      eqUpd.push((a,c,S)=>{o.position.copy(V3(...b[1]).applyMatrix4(S[b[0]]));o.quaternion.setFromRotationMatrix(S[b[0]])})}
    if(k==='sipka_ruke'){const bar=cyl(.013,metal),Ln=arg||.6;eqUpd.push((a,b)=>{const m=a.clone().add(b).multiplyScalar(.5),d=b.clone().sub(a);
      const dir=d.length()>.05?d.normalize():V3(1,0,0);between(bar,m.clone().add(dir.clone().multiplyScalar(-Ln/2)),m.clone().add(dir.multiplyScalar(Ln/2)))})}
    if(k==='sajla_ruke'){const p=V3(...arg.p),kome=arg.kome||'sredina',mat=new THREE.MeshBasicMaterial({color:0x9fb4ff,transparent:true,opacity:.7});
      const c=[cyl(.004,mat),cyl(.004,mat)];const pu=new THREE.Mesh(new THREE.CylinderGeometry(.045,.045,.03,20),plate);pu.rotation.z=Math.PI/2;pu.position.copy(p);scene.add(pu);props.push(pu);
      eqUpd.push((a,b)=>{const ends=kome==='d'?[a]:kome==='l'?[b]:kome==='obje'?[a,b]:[a.clone().add(b).multiplyScalar(.5)];
        c.forEach((o,i)=>{o.visible=!!ends[i];if(ends[i])between(o,p,ends[i])})})}
  }
"""

if __name__ == '__main__':
    import sys
    only = sys.argv[1:]
    for v in VJ:
        if not only or v['slug'] in only: build(v); print('napisano', v['slug'])
