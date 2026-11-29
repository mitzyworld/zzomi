// Mišići po mišićnim skupinama (skupine kao u katalogu vježbi, Modul 5, Dio B).
// hr: hrvatski naziv (standardni anatomski kad ga modul nema), lat: latinski naziv,
// re: koji dijelovi 3D modela (BodyParts3D) čine mišić, pog: smjer gledanja za sliku.
// Za sada samo "noge" (primjer); ostale skupine dolaze poslije.
export const MISICI = {
  noge: [
    { pod: 'Prednja loža natkoljenice (kvadriceps)', misici: [
      { hr: 'Ravni mišić natkoljenice', lat: 'm. rectus femoris', re: /rectus femoris/i, pog: 'front' },
      { hr: 'Lateralni široki mišić', lat: 'm. vastus lateralis', re: /vastus lateralis/i, pog: 'side' },
      { hr: 'Medijalni široki mišić', lat: 'm. vastus medialis', re: /vastus medialis/i, pog: 'front' },
      { hr: 'Srednji široki mišić', lat: 'm. vastus intermedius', re: /vastus intermedius/i, pog: 'front' },
      { hr: 'Krojački mišić', lat: 'm. sartorius', re: /sartorius/i, pog: 'front' },
    ] },
    { pod: 'Stražnja loža natkoljenice', misici: [
      { hr: 'Dvoglavi mišić natkoljenice', lat: 'm. biceps femoris', re: /biceps femoris/i, pog: 'back' },
      { hr: 'Polutetivasti mišić', lat: 'm. semitendinosus', re: /semitendinosus/i, pog: 'back' },
      { hr: 'Poluopnasti mišić', lat: 'm. semimembranosus', re: /semimembranosus/i, pog: 'back' },
    ] },
    { pod: 'Gluteusi (mišići sjedalnog predjela)', misici: [
      { hr: 'Veliki sjedni mišić', lat: 'm. gluteus maximus', re: /gluteus maximus/i, pog: 'back' },
      { hr: 'Srednji sjedni mišić', lat: 'm. gluteus medius', re: /gluteus medius/i, pog: 'back' },
      { hr: 'Mali sjedni mišić', lat: 'm. gluteus minimus', re: /gluteus minimus/i, pog: 'back' },
    ] },
    { pod: 'Aduktori (primicači natkoljenice)', misici: [
      { hr: 'Veliki primicač', lat: 'm. adductor magnus', re: /adductor magnus/i, pog: 'back' },
      { hr: 'Dugi primicač', lat: 'm. adductor longus', re: /adductor longus/i, pog: 'front' },
      { hr: 'Kratki primicač', lat: 'm. adductor brevis', re: /adductor brevis/i, pog: 'front' },
      { hr: 'Češljasti mišić', lat: 'm. pectineus', re: /pectineus/i, pog: 'front' },
      { hr: 'Vitki mišić', lat: 'm. gracilis', re: /gracilis/i, pog: 'front' },
    ] },
  ],
};
