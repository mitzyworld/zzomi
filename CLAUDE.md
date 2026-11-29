# Skripta za tečaj fitnes instruktora

Interaktivna skripta za učenje mišića po vježbama u teretani. Svaka vježba je jedna HTML stranica
(čisti HTML, CSS i JS, bez build alata). Cilj je da sve na kraju živi na mom sajtu.

## Struktura

- `cucanj/index.html` – čučanj (prva vježba, napravljena ručno).
- Ostale vježbe (npr. `ravni-potisak/`, `pec-deck/`) generira `tools/gen-vjezbe.py` iz šablona `tools/sablon-vjezba.html`:
  za novu vježbu dodaj zapis u `VJ` (tekst, mišići po ulogama, položaj tijela, put ruku, oprema, kamera) i pokreni
  `python3 tools/gen-vjezbe.py`. Slika za kockicu: stranica s `#t=0.35&solo=1&bez=1`, spremljena u `assets/vjezbe/`,
  pa u `assets/katalog.js` dodati `url` i `slika`.
- `assets/` – katalog vježbi i regija, mišići po regijama, 3D model tijela, zajednički stil stranica vježbi.
- `materijali/` – ovdje stavi PDF module s tečaja (Modul 3, 4, 5). Modul 5, Dio B je katalog od 60 vježbi
  i tablica najčešćih pogrešaka; skripta prati njihov redoslijed, skupine i nazive.

## Raspored stranice (ne mijenjati bez pitanja)

0. Gore lijevo gumb „← Natrag“ (vraća na regiju na početnoj). Izgled stranice dolazi iz `assets/vjezba.css`
   (svemirska pozadina kao na početnoj, prigušene zvijezde `data-mirno`); nove vježbe ga samo uključe.
1. Naslov: hrvatski naziv, ispod sitno engleski naziv, npr. „Čučanj“ / „squat“.
2. Ispod naslova: Ravan i Osa (provjereno: čučanj = sagitalna ravan, frontalna (poprečna) os),
   pa legenda oznaka kontrakcija u jednom sitnom retku.
3. Tri stupca: lijevo „↓ Spuštanje“, u sredini animirana figura, desno „↑ Podizanje“. Oba stupca uvijek
   jednako vidljiva (bez prigušivanja). Kod vodoravnih pokreta (sprave, sajle) stupci su „← Vraćanje“ i „→ Potisak“/„Spajanje“.
   - Na vrhu stupca: pokreti zglobova (npr. Kuk: fleksija).
   - Zatim sekcije po ulozi mišića, bez okvira (mali sivi naslov + tanka crta), isti redoslijed lijevo i desno:
     agonisti (#D85A30), sinergisti (#E39A1E), stabilizatori (#1D9E75), antagonisti (#378ADD); boja uloge je u kružiću s brojem.
   - Svaki mišić u jednom retku: broj u kružiću (isti broj je na figuri), naziv po terminologiji tečaja, desno siva
     oznaka kontrakcije. Što mišić radi i latinski naziv pojave se ispod na prijelaz mišem ili klik.
4. Sekcije lijevo i desno poravnate su u redovima (CSS grid), figura u sredini je sticky na računalu.

## Oznake kontrakcija (moja terminologija)

- ITE = izotonička ekscentrična
- ITK = izotonička koncentrična
- IM = izometrička
Oznake su u sivom boksu s bijelim slovima.

## Prozor mišića (klik na broj)

Klik na broj (na figuri ili u stupcu) otvara prozor: naslov (naziv iz tečaja), puni anatomski naziv · latinski,
slika(e), Mišićna skupina, dijelovi (ako ih ima), Funkcija, Ostali mišići u skupini, izvor slike.

## Terminologija

- Prati module tečaja: „mišićna skupina“, „stražnja loža“, „prednja loža“, „kvadriceps“, „gluteus“,
  „aduktori“, „listovi“, „trbuh“, „fleksori kuka“, „spuštanje i podizanje“, „hip hinge“.
- Hrvatski (ijekavica) na stranici. Ne izmišljati nazive; kad modul nema naziv, koristiti standardni anatomski.

## Slike

- Smije se koristiti sve što je slobodno za ponovnu upotrebu: javno dobro, CC0, CC BY, CC BY-SA i slične
  otvorene licence (npr. BodyParts3D, Gray's Anatomy, Z-Anatomy, Wikimedia Commons). Prednost ima ono što
  izgleda kao ostale slike (3D tijelo, sivo, mišić u boji). Navesti izvor kad ga licenca traži.
- "Besplatno za gledanje" nije isto što i slobodno za korištenje: ne koristiti slike iz atlasa, aplikacija ili
  sajtova (Muscolino, Kenhub, Fitwill, Fitness Programmer...), ni OpenStax (njihova licenca zabranjuje obradu
  umjetnom inteligencijom).

## Kako želim da se radi

- Jednostavno i jasno, bez ponavljanja iste informacije na dva mjesta.
- Mora lijepo izgledati i na mobitelu.
- Kad mijenjaš nešto, mijenjaj samo ono što sam tražila; ostalo ostaje isto.
- Provjeri stručne činjenice (ravni, osi, uloge mišića), čak i ako su iz mojih bilješki.
