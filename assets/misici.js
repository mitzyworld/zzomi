// Mišići po regijama, kao na prezentaciji tečaja "Glavne mišićne skupine".
// hr: hrvatski naziv (standardni anatomski; prezentacija navodi samo latinski), lat: latinski naziv,
// re: dijelovi 3D modela (BodyParts3D); re: null = mišić nije u 3D modelu, tada slika (Gray's Anatomy ili BodyParts3D) + izvor.
// pog: smjer gledanja za sliku (front, back, side).
export const MISICI = {
  prsa: [{ misici: [
    { hr: 'Veliki prsni mišić', lat: 'm. pectoralis major', re: /pectoralis major/i, pog: 'front' },
    { hr: 'Mali prsni mišić', lat: 'm. pectoralis minor', re: /pectoralis minor/i, pog: 'front' },
    { hr: 'Prednji nazubljeni mišić', lat: 'm. serratus anterior', re: /serratus anterior/i, pog: 'side' },
  ] }],
  ledja: [{ misici: [
    { hr: 'Najširi leđni mišić', lat: 'm. latissimus dorsi', re: null, slika: 'assets/misici/latissimus-dorsi.jpg', izvor: 'BodyParts3D/Anatomography, CC BY-SA 2.1 JP' },
    { hr: 'Trapezasti mišić', lat: 'm. trapezius', re: /trapezius/i, pog: 'back' },
    { hr: 'Rombasti mišići', lat: 'mm. rhomboidei', re: /rhomboid/i, pog: 'back' },
    { hr: 'Uspravljač kralježnice', lat: 'm. erector spinae', re: /iliocostalis|longissimus|(^|\s)spinalis/i, pog: 'back' },
  ] }],
  ramena: [
    { pod: 'Deltoidni mišić', misici: [
      { hr: 'Prednji dio', lat: 'm. deltoideus, pars clavicularis', re: /clavicular part of .*deltoid/i, pog: 'front' },
      { hr: 'Srednji dio', lat: 'm. deltoideus, pars acromialis', re: /acromial part of .*deltoid/i, pog: 'side' },
      { hr: 'Stražnji dio', lat: 'm. deltoideus, pars spinalis', re: /spinal part of .*deltoid/i, pog: 'back' },
    ] },
    { pod: 'Rotacijska manšeta', misici: [
      { hr: 'Nadgrebeni mišić', lat: 'm. supraspinatus', re: /supraspinatus/i, pog: 'back' },
      { hr: 'Podgrebeni mišić', lat: 'm. infraspinatus', re: /infraspinatus/i, pog: 'back' },
      { hr: 'Mali obli mišić', lat: 'm. teres minor', re: /teres minor/i, pog: 'back' },
      { hr: 'Podlopatični mišić', lat: 'm. subscapularis', re: /subscapularis/i, pog: 'front' },
    ] },
  ],
  nadlaktica: [{ misici: [
    { hr: 'Dvoglavi mišić nadlaktice', lat: 'm. biceps brachii', re: /biceps brachii/i, pog: 'front' },
    { hr: 'Troglavi mišić nadlaktice', lat: 'm. triceps brachii', re: /triceps brachii/i, pog: 'back' },
    { hr: 'Nadlaktični mišić', lat: 'm. brachialis', re: /(^|\s)brachialis/i, pog: 'front' },
  ] }],
  trbuh: [{ misici: [
    { hr: 'Ravni trbušni mišić', lat: 'm. rectus abdominis', re: null, slika: 'assets/misici/rectus-abdominis.jpg', izvor: "Gray's Anatomy (1918), javno dobro" },
    { hr: 'Vanjski kosi trbušni mišić', lat: 'm. obliquus externus abdominis', re: /external oblique/i, pog: 'side' },
    { hr: 'Unutarnji kosi trbušni mišić', lat: 'm. obliquus internus abdominis', re: null, slika: 'assets/misici/obliquus-internus.jpg', izvor: "Gray's Anatomy (1918), javno dobro" },
    { hr: 'Poprečni trbušni mišić', lat: 'm. transversus abdominis', re: null, slika: 'assets/misici/transversus-abdominis.jpg', izvor: "Gray's Anatomy (1918), javno dobro" },
  ] }],
  donji: [{ misici: [
    { hr: 'Uspravljač kralježnice', lat: 'm. erector spinae', re: /iliocostalis|longissimus|(^|\s)spinalis/i, pog: 'back' },
    { hr: 'Četvrtasti slabinski mišić', lat: 'm. quadratus lumborum', re: null, slika: 'assets/misici/quadratus-lumborum.jpg', izvor: "Gray's Anatomy (1918), javno dobro" },
    { hr: 'Mnogorazdijeljeni mišić', lat: 'm. multifidus', re: null, slika: 'assets/misici/multifidus.jpg', izvor: "Gray's Anatomy (1918), javno dobro" },
  ] }],
  kukovi: [
    { pod: 'Gluteusi', misici: [
      { hr: 'Veliki sjedni mišić', lat: 'm. gluteus maximus', re: /gluteus maximus/i, pog: 'back' },
      { hr: 'Srednji sjedni mišić', lat: 'm. gluteus medius', re: /gluteus medius/i, pog: 'back' },
      { hr: 'Mali sjedni mišić', lat: 'm. gluteus minimus', re: /gluteus minimus/i, pog: 'back' },
    ] },
    { pod: 'Fleksor kuka', misici: [
      { hr: 'Slabinsko-bočni mišić', lat: 'm. iliopsoas (m. psoas major, m. iliacus)', re: /psoas major|iliacus/i, pog: 'front' },
    ] },
    { pod: 'Aduktori', misici: [
      { hr: 'Veliki primicač', lat: 'm. adductor magnus', re: /adductor magnus/i, pog: 'back' },
      { hr: 'Dugi primicač', lat: 'm. adductor longus', re: /adductor longus/i, pog: 'front' },
      { hr: 'Kratki primicač', lat: 'm. adductor brevis', re: /adductor brevis/i, pog: 'front' },
      { hr: 'Češljasti mišić', lat: 'm. pectineus', re: /pectineus/i, pog: 'front' },
      { hr: 'Vitki mišić', lat: 'm. gracilis', re: /gracilis/i, pog: 'front' },
    ] },
  ],
  prednja: [{ pod: 'Kvadriceps (4 glave)', misici: [
    { hr: 'Ravni mišić natkoljenice', lat: 'm. rectus femoris', re: /rectus femoris/i, pog: 'front' },
    { hr: 'Lateralni široki mišić', lat: 'm. vastus lateralis', re: /vastus lateralis/i, pog: 'side' },
    { hr: 'Medijalni široki mišić', lat: 'm. vastus medialis', re: /vastus medialis/i, pog: 'front' },
    { hr: 'Srednji široki mišić', lat: 'm. vastus intermedius', re: /vastus intermedius/i, pog: 'front' },
  ] }],
  straznja: [{ pod: 'Hamstrinzi', misici: [
    { hr: 'Dvoglavi mišić natkoljenice', lat: 'm. biceps femoris', re: /biceps femoris/i, pog: 'back' },
    { hr: 'Polutetivasti mišić', lat: 'm. semitendinosus', re: /semitendinosus/i, pog: 'back' },
    { hr: 'Poluopnasti mišić', lat: 'm. semimembranosus', re: /semimembranosus/i, pog: 'back' },
  ] }],
  potkoljenica: [{ misici: [
    { hr: 'Dvoglavi mišić lista', lat: 'm. gastrocnemius', re: /gastrocnemius/i, pog: 'back' },
    { hr: 'Plosnati mišić', lat: 'm. soleus', re: /soleus/i, pog: 'back' },
    { hr: 'Prednji goljenični mišić', lat: 'm. tibialis anterior', re: /tibialis anterior/i, pog: 'front' },
  ] }],
};
