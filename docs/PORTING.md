# BattleTech – port na Amigę 68060 (sposób C)

Dziennik portu: stan, decyzje, ustalenia z ROM-u, pomiary. Ogólny plan: `AmigaGAMES\PORTING_PLAN.md`,
wiedza o Mega Drive: `AmigaGAMES\MegaDrive_PORTING.md`, zasady projektu: `CLAUDE.md`.
Kod skopiowany z Streets of Rage 2 (`md/`, `port/pc/`, `port/amiga/`, `tools/`, `game/`; SoR2 0.03, `6684956`,
3.12.2026). `port/amiga/`, `game/sor2_game.h` i nazwy programów są jeszcze w stanie SoR2 (do dopasowania).

## Stan prac

| Krok | Stan |
|---|---|
| 0.1 ROM w `private/rom/btech.md` (kopia `Battletech.bin`), repo (`git init`, ROM poza gitem, `find_rom_bytes.py --git`: 0) | ✅ 3.12.2026 |
| 0.2 Wersja PC: ROM USA w Musashi jako konsola NTSC | ✅ 3.12.2026: licencja → SEGA → Extreme / Malibu → FASA → intro → tytuł → odprawa → wybór broni → zrzut na planetę → rozgrywka, radar |
| 0.2a Suma kontrolna ROM-u | ✅ gra jej nie sprawdza (ścieżka deweloperska `$314–$338` pomijana, `$378 = $FF`) – łatki bez łatki sumy |
| 0.3 Czekanie na klatkę | ✅ 64 miejsca jednego wzorca `cmp.l $FFFF0004,d0 / bgt.b` + flaga `$FFF3E2` (`$1637E`); rozgrywka `$F960` / `$F9C6`, 60 Hz |
| 0.4 Licznik HV | ✅ jedyne trafienie `$75DF6` to dane; 0 odczytów w przebiegu |
| 0.5 Tryby VDP we wszystkich 6 misjach | ✅ H40, przewijanie całych planów, bez kolumn / okna / HV; **cień / podświetlenie (R12 `$89`) w całej rozgrywce każdej misji** – D7: prawdziwy cień w szybkiej drodze |
| 0.6 Wyjątki `$20800C` / `$208008`, pętla `$1FE4A` | ✅ w 6 misjach 0 wykonań poza ROM-em; pułapka z logiem zostaje w porcie |
| 0.7 Skan wykonanego kodu | ✅ 6 misji (17 470 instrukcji): A7 tylko `$300`, bez `MOVEP`/`TAS`/`STOP`/`RESET`/`TRAP`, bez kodu w RAM-ie |
| 0.8 Dźwięk (Z80) | ✅ nagrania + Paula działają (Amiga 1); ⏳ odsłuch, czas wczytania – **GEMS** jak RoboCop: bufor `$A01B40`, wskaźnik `$A00036`, 126 sekwencji, komendy `0B/10/12/16`; podział muzyka / efekty z testu dźwięku – do zrobienia |
| 0.9 Gracze, pady | ⏳ **DUAL START = jeden mech, dwa pady** (obaj sterują), podział funkcji do potwierdzenia; OPTIONS: PASSWORD, MUSIC, SFX (test dźwięku) |
| 0.10 „Trwa rozgrywka” | ⏳ |
| 0.11 Pamięć | ⏳ |
| 0.12 Decyzje użytkownika | ✅ D1–D6 (nazwa, 60 Hz, dźwięk A, GPL 2, dwóch graczy jak SoR2, nagrania tylko w pełnej paczce) |

## ROM

| Pole | Wartość |
|---|---|
| Plik | `private/rom/btech.md` (kopia `private/rom/Battletech.bin`) |
| Nagłówek | `SEGA GENESIS`, `(C)T-22 1994.JUL`, `EXTREME BATTLETECH` / `BATTLETECH`, `GM T-22066 -00`, region `U`, I/O `J`, bez SRAM |
| Rozmiar | 2 MB |
| Suma w nagłówku | `$8103` = obliczona |
| CRC32 / SHA-1 | `409E5D14` / `ee22ae12053928b652f9b9f513499181b01c8429` |
| No-Intro | ⏳ porównanie z DAT-em (użytkownik) |

Wektory (`rom_header.py`): SSP `$FFFFFFFC`, PC `$200`, wyjątki 2–9 `$xx20800C`, TRAP #0 `$208008`, Line A/F `$1FE4A`,
HBlank `$1FE62` (`RTE`), VBlank `$1FE54`, reszta `$1FE50` / `$1FE52`.

## Pierwszy przebieg na PC (3.12.2026)

`port/pc/build.ps1` → `build/sor2_pc.exe` (nazwa z SoR2). `US_NTSC=1`, bez skryptu 3000 klatek, potem 9000 klatek
ze Startem co 1000 klatek od 4000.

- Klatki 0–1100: licencja, SEGA, Extreme Entertainment Group / Malibu Interactive, FASA; 1200–3400 intro
  (mech na planecie, pasy u góry i u dołu); 3600 tytuł „PRESS START TO PLAY”, menu **1P START, DUAL START, OPTIONS**.
- Po Starcie: odprawa (dowódca, „Your first mission takes place on the planet Alshain…”), ekran wyboru broni
  (Gauss Rifle, CR / MGN / LRM), zrzut kapsuły, rozgrywka (widok z góry, mech, pasek u góry), ekran radaru
  (A RADAR, B STATUS, C MISSION).
- Model VDP (3000 klatek): HBlank pusty (3835 przerwań, handler `RTE`), HS tryb 0 (całe plany) we wszystkich klatkach,
  0 klatek z VS co 2 kolumny, 0 cienia, H32 w 3 klatkach (start), 0 odczytów HV. CRAM zmieniany w trakcie 2 klatek,
  VSRAM / HS w trakcie kilku – do sprawdzenia w pełnym przejściu.
- `US_PCHIST=3000-9000` (tytuł, odprawa, broń, misja): brak jednej dominującej pętli; najczęstsze pary
  `$11DB6/$11DBC` 12%, `$15E2A/$15E30` 10%, `$18BEE/$18BF4` 9%, `$1410C–$14122` 14%, `$F960/$F966` 7%,
  `$18296/$1829C` 5% – kandydaci na pętle czekania (do rozpoznania w kodzie, krok 0.3).
- Napisy „gra VBlank-cnt” w logu PC pochodzą z SoR2 (czytają adres SoR2) – do zmiany.

## Ustalenia z ROM-u (PC, 3.12.2026)

Narzędzia dodane w tym porcie: `tools/analysis/bt_find_waits.py` (wzorce czekania), `tools/analysis/bt_refs.py`
(szukanie bajtów), `scan_cov_insn.py` rozszerzony o zapisy A7 i instrukcje uprzywilejowane z pokrycia `US_PCCOV`.

### Start, stos, suma
- `$200`: standardowy kod Segi (TMSS przez `$2F00(a1)`, `move a6,usp` z USP = 0, rejestry VDP, Z80), `move #$2700,sr`, `bra $2FA`.
- **`$300 movea.l #$FFFFFFFC,a7`** – jedyny zapis stałej do A7 w wykonanym kodzie. Na Amidze → stos gry w Fast RAM
  (jak `sp_sites` w Urban Strike; SoR2 brał stos z wektora 0).
- `$30A tst.b $378 / bne $37A`: w ROM-ie `$378 = $FFFF`, więc **ścieżka `$314–$338` jest pomijana** (zapisy pod
  `$208000` / `$20F001` – zestaw deweloperski, suma słów od `$200` do końca z `$1A4` zapisywana pod `$18E`).
  Gra sumy nie porównuje, łatki ROM-u nie wymagają łatki sumy.
- Wyjątki 2–9 i TRAP #0 wskazują na `$20800C` / `$208008` (pamięć zestawu deweloperskiego); w przebiegach
  0 wykonań poza ROM-em. Na Amidze i PC zostaje pułapka z wypisaniem miejsca (krok 3).

### Czekanie na klatkę
- VBlank `$1FE54`: `addq.l #1,$FFFF0004` (licznik klatek), `jsr $16388`, `rte`. `$16388` zapisuje rejestry i
  `$FFCB5E`, przy `$FFF3E3 ≠ 0` wysyła do VDP dane z RAM-u (`$FFF2DC…` do CRAM itd.).
- **Jeden wzorzec, 64 miejsca**: `move.l $FFFF0004,d0 / addq.l #N,d0 / cmp.l $FFFF0004,d0 / bgt.b *-6` –
  czekanie N klatek; łatane 8 bajtów `cmp.l + bgt.b` → `jsr HAL` (6 B) + `nop`, HAL śpi, dopóki
  `d0 > licznik` (porównanie ze znakiem). Lista: `bt_find_waits.py`. Wariant z `$FFF3F6` (`$14114`: czekanie
  do 2 klatek od ostatniego razu) ma ten sam wzorzec.
- Flaga `$FFF3E2`: `$1637E tst.b $FFF3E2 / bne.b` (procedura, 56 wywołań `jsr $1637E`) – czekanie, aż VBlank
  wyśle zlecone dane. Łatać tak samo (`tst.b + bne.b` → `jsr HAL`).
- **Pętla rozgrywki `$F950`** (`US_PCHIST` 6500–7000: 26% próbek w `$F960`, 5% w `$F9C6`): dwie połówki,
  każda zaczyna się czekaniem na 1 VBlank (`$F960` i `$F9C6`), potem logika / rysowanie (`$11144`, `$FE54`,
  `$220E`, `$AD5C`, `$458E`, `$9380`… i `$E5F8`, `$FEB2`). **Gra pracuje w każdej klatce, 60 Hz.**
  Adresy powrotu z łatek `$F968` / `$F9CE` = „trwa misja” (do potwierdzenia we wszystkich misjach, krok 0.10).
- W tytule, odprawie i wyborze broni czekania z innych miejsc (`$11DB6` co 4 klatki, `$15E10`/`$15E2A`,
  `$18BEE`, `$1410C`/`$1411C`, `$18296`).

### Licznik HV, uprzywilejowane
- `$C00008` występuje raz (`$75DF6`) w tablicy danych – gra nie czyta licznika HV.
- Uprzywilejowane w wykonanym kodzie: `move #$2700/$2300,sr` (start), pary `move sr,-(a7) / ori #$700,sr /
  move (a7)+,sr` w procedurach Z80 `$1D0A–$1E2A`, `rte` VBlanku. Częstość na klatkę – zmierzyć (`[priv]` na Amidze).

### Dźwięk – GEMS
- `$1D84`: reset Z80, BUSREQ, kopia sterownika **`$484–$1D09` (6278 B) do `$A00000`**, zerowanie do `$A01FFF`;
  `$1DC4`: zwolnienie resetu.
- `$1DEC…`: wpis komendy do **bufora kołowego 64 B `$A01B40`, wskaźnik zapisu `$A00036`** (`FF <kod> <arg>`,
  `andi.b #$3F`) – układ GEMS jak w RoboCopie (`MegaDrive_PORTING.md` rozdz. 9). Napisów „GEMS” w ROM-ie nie ma.
- `$1D0A`: uścisk dłoni – `$A01B20 = 1`, czekanie, aż `$A01B21 = 0` (w RAM-ie Z80 po kopii sterownika jest 0,
  więc bez Z80 nie blokuje). `$1D48`: `$A01B20 = 0`.
- Log `US_SNDLOG=2` (9000 klatek: intro, tytuł, odprawa, misja z ogniem; `tools/gems_parse.py`): komendy tylko
  **`0B` + 12 B** (banki), **`10 nn`** start (293×), **`12 nn`** stop (6×), **`16`** stop wszystkiego (8×) – jak w RoboCopie.
  Uruchomione numery: `00 01 09 12 21 23 3B 3C 3D 41 43 4D 4E 51 56 6B 6E 71 75 77 79 7A 7B` (najczęściej `4D`, `6E`,
  `77`, `23`, `21` – efekty broni i kroków).
- Banki z `0B` (3 B każdy, little endian): instrumenty `$1ADEBA` (118), obwiednie `$1AED6D` (25), **sekwencje
  `$1AEEA7` – 126 (`$00–$7D`)**, próbki `$1B51D2`. Ten sam zestaw banków w całym przebiegu.
- Dalej: podział muzyka / efekty z testu dźwięku w OPTIONS (MUSIC / SFX – tablice numerów w ROM-ie), nagrania
  `US_GEMSREC` (każde w osobnym procesie), zapętlone efekty i ich stop (`12 nn`), tykacz czytający bufor na Amidze.

### Gracze i pady (PC, 3.12.2026, wstępnie ze zrzutów)
- Tytuł: **1P START, DUAL START, OPTIONS** (strzałki + Start). OPTIONS: PASSWORD, MUSIC 00, SFX 00, EXIT
  („START or A = select, B = exit, C = next option”) – **test dźwięku**, z niego lista utworów i efektów.
- Rozgrywka 1P / pad 1: strzałki = ruch mecha (przewijanie), **A = ogień** (Gauss: ładowanie, pasek ciepła,
  „DANGER – HEAT”), **B = zmiana broni** (licznik amunicji 20 → 344 MGN), Start = ekran radaru
  (A RADAR / B STATUS / C MISSION). Rola C w misji – do ustalenia.
- **DUAL START: jeden mech, oba pady działają.** Pad 2 też porusza mechem (strzałki w górę / w prawo zmieniają
  kierunek nóg i przewijanie), A pada 2 dał pojedynczy strzał. Prawdopodobnie jeden gracz kieruje nogami, drugi
  korpusem i bronią – **podział do potwierdzenia** (odczyt pada w RAM-ie gry, procedura czytająca `$A10003`/`$A10005`
  przez rejestr) i w instrukcji gry.
- Do portu: sterowanie dwóch graczy z SoR2 (`CONTROL=` / `CONTROL2=`, `md_pad2_set`) pasuje bez zmian; okno
  startowe z nazwami akcji BattleTech.

### Misje i hasła (PC, 3.12.2026)
- Ekran OPTIONS > PASSWORD (`$1B4xx–$1B7xx`): 6 znaków z alfabetu `$1B184` („0123456789BCDFGHJKLMNPQRSTVWXYZ?”),
  siatka 10 kolumn (numer = wiersz × 10 + kolumna, kursor `$FFF7A8` / `$FFF7A6`), bufor `$FFF7AA`, licznik `$FFF7A4`.
- Tablica haseł `$1B0A6` (5 × 6 znaków): `STJNNN` = misja 2, `BLLTCH` = 3, `BBYLND` = 4, `GRBCHV` = 5, `BMBRMN` = 6
  (numer 0–4 do `$FFCB36`, ekran „MISSION=N” przez 60 klatek, powrót do tytułu). **Gra ma 6 misji.**
- Hasła specjalne: `BRN521` (`$FFCAC2 = 1`, znaczenie do ustalenia – kod / tryb?), `MCHLCS` (`jsr $1900C`).
- Wpis do `$FFCB36` w czasie odprawy nie wystarcza (odprawa i mapa z misji 1, przy 5 kapsuła się nie otwiera) –
  wybór misji tylko przez ekran hasła.
- **Demo:** po haśle bez Startu tytuł przechodzi w demo wybranej misji („PRESS START TO PLAY” na rozgrywce) –
  powtarzalna scena do pomiarów na Amidze bez skryptu wejść.
- `tools/bt_password_script.py HASLO|- 3700 plik [klatki]`: skrypt wejść PC – wpisanie hasła strzałkami i A,
  start 1P, odprawa i wybór broni Startem, potem chodzenie z ogniem (A) i zmianą broni (B).

### Tryby VDP we wszystkich misjach (PC, 3.12.2026)
Przebiegi `build/mis1..6` (`bt_password_script.py`, misja 1 bez hasła, 2–6 z hasłem, po 12 000 klatek chodzenia
z ogniem, `US_VDPSTATS=1`, `US_PCCOV`, `US_SNDLOG=2`); wszystkie doszły do rozgrywki (trawa / baza, pustynia z
licznikiem czasu, dżungla, śnieg i lód, las).
- H40, V28, przewijanie poziome i pionowe całych planów (HS tryb 0 w 100% klatek), 0 klatek z kolumnami,
  okno nieużywane (R17 = R18 = 0), HBlank pusty, 0 odczytów HV. H32 tylko w 3 klatkach startu.
- **Cień / podświetlenie (R12 = `$89`) przez całą rozgrywkę w każdej misji** (od zrzutu kapsuły do końca,
  5 200–9 600 klatek na przebieg; poza misją R12 = `$81`). Na zrzutach PC (wzorzec `vdp_ref.c` z cieniem) widać
  przyciemniony teren pod mechami i pojazdami – gra rysuje cienie sprite'ami-operatorami (kolor `$3F` palety 3
  = cień, `$3E` = podświetlenie) i/lub priorytetem planów.
- Szybka droga z SoR2 / Ranger X ma dla cienia tylko „wariant a” (bez efektu, `MegaDrive_PORTING.md` 12.1) –
  cienie mechów zginęłyby albo byłyby pełnym kolorem. Wzorzec daje indeksy 0–191 (normalny / cień / podświetlenie),
  które mieszczą się w palecie 256 ekranu 8-bit, ale **pióra 64–66 (kolory 17–19 wskaźnika myszy) kolidują
  z blokiem cienia 64–127** – przy cieniu kolory 17–19 trzeba przenieść gdzie indziej (np. 192–194).
- Dźwięk w 6 misjach: 49 numerów GEMS (`00 01 03 04 05 07 08 09 0A 0F 12 1D 21 23 29 2D–30 34 36–3B 3D 3F 41 43 4D 4E
  51 56 57 5D 60 63 68–6B 6E 71 75 77 79–7B`).

### Jak gra używa cienia (PC, 3.12.2026, `US_SHSTATS=1` + `US_CHECK_LINES=1`)
Liczniki we wzorcu `vdp_ref.c` (`md_sh_stats`, wzorzec liczony dwa razy na klatkę – bez i ze sprite'ami),
6 misji po 18 500 klatek:

| Misja | piksele z cieniem wł. | plany niskie (cień) | operator `$3F` | operator `$3E` | sprite niski w cieniu / kolor 14 | operator nad sprite'em |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 3 659 M | 194 560 | 19,4 M | 0 | 0 / 0 | 151 746 |
| 2 | 3 391 M | 194 560 | 12,6 M | 0 | 0 / 0 | 0 |
| 3 | 3 339 M | 194 560 | 17,3 M | 0 | 0 / 0 | 123 182 |
| 4 | 3 275 M | 194 560 | 11,4 M | 0 | 0 / 0 | 0 |
| 5 | 3 372 M | 194 560 | 12,1 M | 0 | 0 / 0 | 0 |
| 6 | 3 204 M | 194 560 | 11,9 M | 0 | 0 / 0 | 0 |

- Plany są w rozgrywce w wysokim priorytecie – cień od niskich planów tylko w pojedynczych klatkach przejścia
  (ta sama liczba w każdej misji).
- **Cień robią wyłącznie sprite'y-operatory `$3F`** (ok. 300–500 pikseli na klatkę): przyciemniają plan pod spodem.
  Podświetlenia nie ma.
- Operator nad innym sprite'em (misje 1 i 3, ok. 1% pikseli operatora): na VDP widać przyciemniony **plan**,
  niższy sprite znika – szybka droga musi to odtworzyć.

Plan szybkiej drogi z cieniem (D7, ogólny, do przeniesienia do Ranger X):
1. Paleta ekranu 8-bit: normalne 0–63 (17–19 → 192–194), cień 64–127, podświetlenie 128–191; `LoadRGB32` trzech bloków.
2. Zwykła szybka droga z operatorami `$3E`/`$3F` pomijanymi przy rysowaniu sprite'ów, potem przebieg operatorów:
   dla pikseli, gdzie wierzchni sprite to operator i jest „wybrany” (sprite wysoki albo brak nieprzezroczystego
   wysokiego planu) – wynik = złożenie samych planów w tym pikselu + 64 (cień) / + 128 (podświetlenie).
3. Linie, w których jest piksel z oboma planami niskimi (cień od priorytetu), na razie drogą wzorcową z prawdziwym
   cieniem (w BattleTech rzadkie); pełna obsługa – przy przenoszeniu do Ranger X.
4. Sprawdzenie: `US_CHECK_LINES` porównuje z wzorcem **pełne indeksy 0–191** (nie `& 63`) – 0 różnic.

### Szybki cień – wynik na PC (3.12.2026)
Zrobione w `md/` (wspólne, do przeniesienia do Ranger X):
- `md_render_sh` (PC 1, Amiga na razie 0), `md_render_sh_lut[256]`: indeks 0..191 → pióro ekranu (PC tożsamość).
- Klatka z cieniem idzie szybką drogą, gdy nie ma przewijania kolumn ani okna i w żadnej linii oba plany nie są
  niskie (`sh_line_lowlow`, najpierw tani test „cały plan w linii wysoki”); inaczej droga wzorcowa z pełnymi indeksami.
- Przy cieniu bez `line_all_fused` (bit 7 bufora = podświetlenie).
- Po złożeniu klatki `sh_ops_pass`: linie, w których jest sprite palety 3, liczone wzorcem w trybie „tylko operatory”
  (`md_ref_ops_line`, `vdp_ref.c`) – zmieniane są tylko piksele z operatorem jako wierzchnim sprite'em.
- Poprawka wspólna: `lines_slow` unieważnia zachowane plany bufora (`md_render_pk_forget`) – bez tego szybka klatka
  po wzorcowej przywracała tylko pola ze sprite'ami (2 klatki z różnicami na misję przy przejściach; błąd był też w SoR2).

`US_CHECK_LINES=1`, porównanie **pełnych indeksów 0..191**, 6 misji × 18 500 klatek: **0 różnych pikseli** (z i bez
sprite'ów). Klatki z cieniem szybką drogą 22 344–25 520 na misję, wzorcem 2. Linie-kandydaci ok. 27–47 na klatkę,
linie z operatorem ok. 12–16 na klatkę.

Dalej (Amiga): paleta 3 bloków (0–63 normalne, 64–127 cień, 128–191 podświetlenie), kolory 17–19 na pióra 192–194,
`md_render_sh = 1`, pomiar kosztu `sh_ops_pass` na prawdziwej Amidze (jeśli drogi: własny przebieg operatorów zamiast
wzorca na linię).

### Faza 3: pierwszy start na Amidze (3.12.2026)
- `game/btech_game.h` + `port/amiga/native/main_native.c`: 64 łatki czekania N klatek (`cmp.l $FFFF0004,d0 ; bgt.b` →
  `jsr bt_hal_wait_asm ; nop`, szukane wzorcem w ROM-ie, log „64 miejsc”), `$1637E` (flaga `$FFF3E2`) → `jsr bt_hal_flag_asm`,
  stos `$300 movea.l` → Fast RAM; bez łatek sumy i dźwięku (GEMS na Z80, RAM Z80 jako pamięć – cisza bez blokady).
- WinUAE i Amiga 2 (Warp 7060): logo, tytuł, intro, demo rozgrywki (`$F966` / `$F9CC`) działają natywnie; pamięć po
  wyjściu bez zmian (`Avail FLUSH` przed i po: 210 987 056 / 210 987 056 B Fast).
- Render po czekaniu na flagę `$FFF3E2`: logo SEGA / Extreme / FASA czekają tylko tam – bez renderu ekran stał na
  „PRODUCED BY” ok. 20 s i przeskakiwał do intro.
- **Tryb RTG 320×240** (Amiga 2: `csgfx:320x240 8bit`) przy obrazie 224 linii: 16 linii pod obrazem pokazywało pamięć
  spoza bitmapy (brązowy pas pod intro – zgłoszenie użytkownika). Ekran ma teraz wysokość trybu, obraz na środku,
  pasy piórem 255 (czarne w obu układach palety). Użytkownik: „teraz OK”. Dotyczy wspólnego kodu wszystkich portów MD.

### Cień na Amidze (D7, 3.12.2026, Amiga 2 – Warp 7060, demo z tytułu, `AUTOQUIT=9000`)
Paleta ekranu klatki z cieniem: pióra 0..191 = indeksy wzorca (17–19 gry na 192–194), 195 / 196 nakładki, 255 pasy.

| Wersja | klatka z cieniem (render) | w tym przebieg cienia | pominięte klatki |
|---|---:|---:|---:|
| `SHBASE` (cień pominięty, szybka droga – punkt odniesienia) | 13,0 ms | – | 32 |
| `NOSH` (dawniej: klatki z cieniem drogą wzorcową) | – | – | 539 |
| wzorzec na linię (`md_ref_ops_line`) | 25,7 ms | 8,5 ms | 313 |
| własny przebieg, piksel po pikselu | 23,0 ms | 5,6 ms | 266 |
| + lista sprite'ów raz na klatkę, pamięć testu niskich planów | 20,6 ms | 4,4 ms (test planów 0,3) | 197 |
| + dekodowanie wierszami komórek, wierzchni sprite raz na linię | 19,9 ms | 3,6 ms | 183 |
| + układ palety z bitem 7 (plany w jednym przebiegu także przy cieniu) | **17,7 ms** (`NOSH2` w tym samym przebiegu: 20,0) | 3,7 ms | 128 (`NOSH2`: 189) |

**Układ palety z bitem 7 przy cieniu (3.12.2026).** Pióra: 0..63 zwykłe kolory, kolory 17–19 (wskaźnik myszy) na
pióra 16/32/48 (indeksy przezroczyste – plany i sprite'y ich nie dają, tylko tło), 64..127 cień, 128..191 kopia 0..63
(bit 7 = plan wysoki, `line_all_fused`), 195 / 196 nakładki, 255 pasy. Bez piór podświetlenia: układ działa, dopóki gra
nie użyła podświetlenia (`md_stat_sh_hl`, BattleTech: 0 we wszystkich misjach) i tło żadnej linii nie jest
indeksem 16/32/48 (`md_render_sh2_ok`); inaczej klatka w układzie trzech bloków. Opcja `NOSH2` wyłącza.
PC `US_SHALLF=1 US_CHECK_LINES=1`, 6 misji × 18 500 klatek, porównanie po zamianie pióra na indeks wzorca: 0 różnic
(z i bez sprite'ów). Amiga 2 (demo, `AUTOQUIT=9000`): klatka z cieniem 20,0 → 17,7 ms, pominięte klatki 189 → 128;
`Avail FLUSH` przed i po: bez zmian. Cel ok. 11 ms; następne: przebieg cienia (3,7 ms), linie planów B+A (5,4 ms).

**Rozgrywka misji 1 (Amiga 2, 3.12.2026):** skrypt PC `mis1/s.txt` (start, odprawa, chodzenie z ogniem i zmianą broni),
`AUTOQUIT=14000`, ok. 8 400 tyknięć rozgrywki. Klatka z cieniem średnio **12,2 ms** (7 544 klatek, przebieg cienia
3,7 ms), pominięte klatki obrazu 680; okna 250 tyknięć w rozgrywce: wolne 0–10 % (plan B ~6 ms, sprite'y + cień
~4,5 ms, wysłanie 1,5 ms). `NOSH2`: 16,3 ms (3 711 klatek), pominięte 817 – ale przebieg się rozjechał (mech zginął
wcześniej, od okna 49 inny ekran), więc to porównanie tylko orientacyjne. Wejścia ze skryptu idą po tyknięciach;
rozjazd dwóch przebiegów do sprawdzenia (różna liczba VBlanków z trapu po IPL?). Pamięć przed i po: bez ubytku.

Każda wersja: PC `US_CHECK_LINES` 6 misji × 18 500 klatek, pełne indeksy – 0 różnic. Rozkład (`OPSDBG`): sama lista
sprite'ów linii ~0,8 ms, piksele ~2,4 ms, plany ~0,9 ms. Pozostałe ~3 ms różnicy: przy cieniu wyłączone „wszystkie plany w
jednym przebiegu” (`line_all_fused`, bit 7 = plan wysoki), bo pióra 128+ są podświetleniem. Dalej: układ palety, w którym
bit 7 zostaje (17–19 na wolne pióra indeksów przezroczystych 16/32/48 ≠ tło), podświetlenie tylko gdy potrzebne.

### Rejestry sterowania portów i zimny start (3.12.2026, zgłoszenie koordynatora po SoR2)
- BattleTech czyta je tylko w kodzie startowym Segi: `$200 tst.l $A10008 ; bne ; tst.w $A1000C ; bne $28C` (zera =
  zimny start → pełna inicjalizacja `$210–$28A`). Pozostałe odwołania (`$22C0`, `$23C8`) to zapisy (kierunek TH).
- `md/md.c` zwracał pod `$A10009` / `$A1000B` stan linii TH pada (`$40` po włączeniu), a `$A10008/A/C/D` były
  nieobsłużone (`$FF`) – gra przy każdym włączeniu skakała do `$28C` jak po resecie. Poprawka SoR2 (4134328, tylko
  `$A1000D`) by tu nie wystarczyła: `tst.l` czyta też `$A10009`.
- Teraz `$A10009/B/D` = ostatnio zapisana wartość (po włączeniu 0), `$A10008/A/C` = 0. PC: inicjalizacja wykonana
  (pokrycie od `$210`), „PRODUCED BY” już w klatce 200, dalej te same sceny; 6 misji ze skryptami doszło do rozgrywki,
  `US_SHALLF=1 US_CHECK_LINES=1` 0 różnic. Gra nie ma ustawień zależnych od tego testu (opcje: MUSIC / SFX / hasło).

### Złożone plany całej mapy (`s_cc`, 3.12.2026)
Statystyka PC (`[sc]`, misje 1 i 4): ok. 55 % klatek bez zmiany planów (zachowane plany), z pozostałych ok. połowa to
równe przesunięcie obu planów bez nowych kafelków, ćwierć z nowymi kafelkami, ćwierć z różnym przesunięciem A/B
(intro, menu). Dziennik rozgrywki misji 1 (`US_SCLOG`, 400 klatek): **przewinięcie A = B (bezwzględnie) w każdej
klatce**, krok 0–3 px.
- `md/vdp_lines.inc`: gdy w każdej linii przewinięcia A i B są równe, bez okna i kolumn – `s_cc` = złożenie B, A
  niskiego, B wysokiego i A wysokiego (bit 7) w przestrzeni planu, jak `line_all_fused`. Komórka składana na nowo tylko
  po przerysowaniu komórki B lub A (`s_cc_ok`, zerowane w `bc_render_cell` / `ac_render_cell`); linia = kopia
  z zawinięciem. Opcje `NOCCACHE` (Amiga), `US_NOCCACHE` (PC).
- PC `US_SHALLF=1 US_CHECK_LINES=1`, 6 misji × 18 500 klatek: 0 różnic; złożone plany w ok. 29 000 z 37 000
  renderów, 2–6 składanych komórek na render.
- Amiga 2, rozgrywka misji 1 (ten sam skrypt, `AUTOQUIT=14000`):

| | klatka z cieniem | plan B (okna rozgrywki) | pominięte klatki obrazu |
|---|---:|---:|---:|
| `NOCCACHE` | 14,3 ms | 5,5–8,4 ms | 1 105 |
| złożone plany | **11,6 ms** | **3,8–5,0 ms** | **317** |

  Pamięć przed i po: bez zmian. Wolne w rozgrywce dalej 3–8 %: teraz największe są sprite'y + cień (4–6 ms).
  (Dwa przebiegi z tym samym skryptem znowu się trochę rozjechały – 4 120 / 3 861 czekań w misji.)

### Operatory cienia w przebiegu sprite'ów (3.12.2026)
W klatkach ze złożonymi planami (`s_cc`) i bez pikseli z oboma planami niskimi `render_sprites_fast` rysuje sprite'y
palety 3 piksel po pikselu: kolory 14/15 = piksel `s_cc` (bit 7 = plan wysoki) – przy niskim operatorze nad planem
wysokim plan, inaczej `sh_lut[indeks + 64 × tryb]` (cień / podświetlenie); zwykłe kolory jak sprite. Osobny przebieg
`sh_ops_pass` (lista sprite'ów każdej linii, wierzchni sprite, plany z VRAM) wtedy nie idzie. Opcje `NOOPSIN` /
`US_NOOPSIN`. PC 6 misji: 0 różnic, przebieg operatorów 0 linii.

| Amiga 2, rozgrywka misji 1 | klatka z cieniem | sprite'y + cień (okna) | pominięte klatki | wolne |
|---|---:|---:|---:|---:|
| `NOOPSIN` | 11,5 ms (cień 3,9 ms) | 4,7–6,2 ms | 348 | 3–12 % |
| cień w sprite'ach | **8,7 ms** | **2,2–3,5 ms** | **17** | **12–29 %** |

Pamięć przed i po: bez zmian. Od pierwszego pomiaru w rozgrywce (12,2 ms, 680 pominiętych) klatka z cieniem
skróciła się o ok. 30 %, prawie bez pominiętych klatek obrazu.

### Misje 2–6 na Amidze 2 i błąd pionowych pasów (3.12.2026)
Skrypty PC `mis2..6/s.txt` (hasło, start, chodzenie z ogniem), `AUTOQUIT=14000`, wszystkie doszły do rozgrywki:

| Misja | klatka z cieniem | pominięte klatki obrazu |
|---|---:|---:|
| 1 trawa / baza | 8,7 ms | 17 |
| 2 pustynia | 6,5 ms | 16 |
| 3 | 8,3 ms | 13 |
| 4 dżungla | 8,1 ms | 19 |
| 5 śnieg | 8,0 ms | 15 |
| 6 | 8,9 ms | 12 |

**Błąd (zgłoszenie użytkownika):** pionowe pasy ok. 8 × 64 px (zimowa plansza, dżungla, ekran odprawy – „przechodziły
też do menu”). Przyczyna: `s_bh` (piksele B wysokiego) po przydziale nie był czyszczony, a `bh_render_cell` czyści
komórkę niską tylko, gdy nie jest oznaczona jako pusta; `line_all_fused` czytał `s_bh` tylko w wierszach z komórkami
wysokimi, złożone plany `s_cc` – zawsze. Na PC świeża pamięć jest wyzerowana, na Amidze nie. Poprawka: zerowanie
`s_bh` i znaczników pustych przy przydziale. Test: na PC `plane_alloc` wypełnia bufory wzorem `$5A` (`US_PLANE_ZERO`
wyłącza) – bez poprawki 30 % pikseli różnych od klatki 6, z poprawką 6 misji × 18 500 klatek 0 różnic. Amiga 2:
16 zrzutów misji 2 i 4 (hasło, odprawa, rozgrywka) bez pasów, pamięć przed i po bez zmian.

### Dźwięk: nagrania GEMS i Paula (droga A, 3.12.2026)
- **Nagrania na PC:** `US_GEMSREC` (jak RoboCop), 126 sekwencji `$00–$7D`, 8 procesów (`rec_*.log`), limit 240 s;
  czas nagrania liczony dla klatki NTSC (16,683 ms, wcześniej na sztywno 20 ms PAL). **Nagłówek WAV miał zawsze
  52 781 Hz** (PAL); w NTSC próbka YM = 144 cykle 7 670 454 Hz = **53 267 Hz** – nagłówek poprawiony
  (`md_audio.c`), istniejące nagrania przeliczone `--rate 53267` (bez tego o 0,9 % za nisko).
- **Muzyka z komend gry w 6 misjach** (`US_SNDLOG=2`): `00` tytuł, `09` start (0,8 s), `0A` ekran hasła, `01` misje 1
  i 3, `03` misja 2, `08` misja 4, `05` misja 5, `07` misja 6, `04` po zniszczeniu mecha; gra zatrzymuje muzykę misji
  (`12 nn`) po ok. 900 klatkach. `02`, `06`, `0B`, `0C` też zapętlone utwory (nie wystąpiły w przebiegach) – zestaw 1.
  Cisza: `0D`, `0E`, `7C`.
- **Logo i intro są ciche w oryginale:** pierwsza muzyka w klatce 1118 (tytuł); MAME 0.289 (`-wavwrite`, 25 s) i PC:
  cisza przez ~18 s, potem `00`.
- `tools/snd_convert_bt.py` (kopia `snd_convert_rc.py`): muzyka z listy `--music-ids` (nie z długości – lekcja
  RoboCopa 0.03), pętle korelacją; zapętlone efekty (`42–45`, `48`, `49`, `60`, `61`, `65`, `66`, `6A`, `7D`)
  przycięte do 30 s (`--fx-max`; gra gra np. `60` po 0,85 s) – 99 → 62 MB. Wszystko mono.
  `private/sounds/amiga` (123 nagrania), tylko pełna paczka.
- **Amiga:** `snd_gems_poll` co tyknięcie czyta bufor komend w RAM-ie Z80 – bez łatek kodu gry. Amiga 1, misja 1
  (`SOUND=…`, 14 000 tyknięć): 2332 komendy GEMS, 0 nieznanych, 0 brakujących nagrań, 0 przerw Pauli, mikser
  0,29 ms na tyknięcie (maks. 1 ms), muzyka wczytywana na żądanie (najdłużej 280 ms), szczyt miksu 8192
  (obcinanie – do odsłuchu). Pominięte klatki obrazu 87 (Amiga 1). Wczytanie efektów przy starcie (16 MB z dysku)
  trwa kilkadziesiąt sekund – do skrócenia. Użytkownik: „teraz ok”.

### Zgłoszenia bug001/bug002: pasy w menu – stos gry brany za port Z80 (3.12.2026, Amiga 1)
- Objaw (gra z dźwiękiem): różowo-zielone pionowe pasy na całym ekranie hasła / wyboru broni. `US_BUGBIN=bugNNN.bin`
  (nowe na PC: klatka ze stanu VDP zgłoszenia, wzorzec i szybka droga): **wzorzec rysuje to samo, 0 różnic** – zła
  jest zawartość VRAM: plan A ($8000) cały `$FFFF` zamiast zer (PC: `US_DUMP_FRAMES` zapisuje teraz też `state.bin`
  w formacie zgłoszenia).
- Gra czyści plan A wypełnieniem DMA (`$2238`, `$8000`, `$1000` B, krok 1); bajt wypełnienia z
  `move.w 12(sp),$C00000`. Na Amidze ten zapis emuluje `bus_fast.c`; odczyt `12(sp)` szedł przez `mem_read`, a
  `is_md_io()` patrzyło tylko na dolne 24 bity. **Stos gry w Fast RAM Amigi 1: `$42A4D1D8` → `$A4D1D8` = obszar
  Z80/YM → odczyt `$FF`.** Na Amidze 2 stos `$09C9B0A0` (`$C9B0A0`, poza VDP) – błąd zależy od adresu stosu, z 16 MB
  nagrań przesunął się w zły obszar.
- Poprawka: `is_md_io()` tylko dla adresów z górnym bajtem `$00` / `$FF`. Amiga 1, z dźwiękiem, stos dalej
  `$42A4F368`: hasło, odprawa, wybór broni, misja 2 – czysto; pamięć przed i po bez zmian.
- **Wspólny kod:** ten sam `bus_fast.c` mają SoR2, RoboCop, Contra, Ranger X, Urban Strike (zgłoszone koordynatorowi).

### Brak muzyki w intro na Amidze – restart sterownika GEMS (3.12.2026, zgłoszenie użytkownika z filmem)
- Muzyka intra to `10 00` w klatce 1118 (przelot nad pustynią, PC i MAME). Na Amidze 1 bez wejść: dziennik komend
  (nowe w logu: `[snd] komendy GEMS (tyknięcie kod arg)`, `wczytania muzyki`) – tylko `16` w 264, potem nic.
- Gra **restartuje sterownik Z80 przy każdej zmianie ekranu** (`$1D84`: kopia sterownika, zera do `$1FFF`;
  PC: klatki 5, 202, 443, 1116, 3395, 3397, 3490, 4120…), więc wskaźnik zapisu `$36` wraca do 0, a potem gra pisze
  `FF 0B` (13 B) i komendę. `snd_gems_poll` trzymał stary wskaźnik odczytu: gdy nowy wskaźnik zapisu wypadł
  równo na niego (15 po `0B`+`16`), komendy znikały (drugie `16`, `10 00`).
- Poprawka: znacznik `$A5` w `$1FFF` RAM-u Z80 (68k go nie używa); restart go zeruje → odczyt od 0 (po restarcie
  same zera, pomijane). Amiga 1, 4200 tyknięć bez wejść: 7 restartów, `16`@266, `16`@536, **`10 00`@1247**,
  `7A 41 09` (demo), utwór `00` wczytany w 1256 (320 ms) – użytkownik: „jest dźwięk”. Pamięć przed i po bez zmian.
- **Wspólny kod:** RoboCop (GEMS, ten sam `snd_gems_poll`) – sprawdzić, czy też restartuje sterownik.

### Nazwy BattleTech i ekran „LOADING xx%” (3.12.2026, Amiga 1)

- Pozostałości SoR2 zamienione na BattleTech: tytuły okna i ekranu, `$VER: BattleTechNative`, okno F10
  („BUG REPORT BUGnnn - BATTLETECH”), WarpReport (`GAME="BattleTech"`, `VERSION=BattleTech-<v>`), log
  `RAM:BattleTech.log`, procesy `btech-*`, okno startowe (`BattleTech.prefs`, ROM `rom/btech.md`, akcje Broń A/B/C,
  `ENV:BattleTechAutoPlay`).
- Wczytywanie nagrań (15,7 MB efektów; muzyka dalej na żądanie) trwało kilka sekund przy pustym ekranie. Teraz
  ekran P96 gry otwiera się przed wczytaniem (`scr_open_p96`, ten sam ekran na całe życie programu – wyciek Warpa)
  i pokazuje „LOADING xx%”; postęp w bajtach (`snd_progress` w `snd_load`, pierwszy przebieg po `index.txt`).
- Amiga 1: napis widoczny (zrzut `clutshot`: „LOADING 2%”), potem intro FASA z dźwiękiem. `Avail FLUSH`: drugi start
  gry i samo okno startowe – różnica 0; pierwszy start po długiej przerwie –247 KB (jednorazowe zasoby systemu,
  kolejne starty już nic nie zabierają).

### Wydanie 0.04 (faza 5, 3.12.2026)

- Numer 0.04 (pierwsze wydanie; 0.03 miały kompilacje testowe po SoR2). Próg pamięci: 16 MB bez dźwięku, z dźwiękiem
  ok. 32 MB (`MEM_MUSIC_KB`: efekty 15,4 MB stale w pamięci, dwa utwory muzyki do 5 MB, ROM 2 MB).
- Ikona programu z okładki od użytkownika (`private/Battletech_kafelek.jpeg`, kadr `51 30 1210 756` bez czarnych pasów,
  112×70, 64 kolory) → `port/amiga/launcher/BattleTech.info`; szuflada z logo WARP. Kafelek WARP HUB 224×140
  `private/battletech_tile_224x140.png` (kadr `51 30 1261 786`) – przekazany koordynatorowi.
- Teksty `docs/release/amiga` (PL/EN, historia PL/EN/DE, `Install.txt`, ReadMe `rom/` i `sounds/`), `README.md`.
  Najdłuższa nazwa z `.info`: `BattleTech_release_en.txt.info` = 30 znaków.
- `tools/make_release.sh`: publiczny ZIP 196 KB, 21 plików, `find_rom_bytes.py`: 0; pełny
  `private/BattleTech-0.04-full.zip` 39 MB (+ `rom/btech.md`, 123 nagrania). `make_zip.py`: bit E dla `BattleTech`,
  `BattleTechNative`, `WarpReport`. `public_exclude.txt` + narzędzia nagrań BattleTech.
- `tools/bt_release_test.sh` na Amidze 1 (A1200, Warp 1260): ZIP rozpakowany na dysk, ROM i nagrania dokopiowane;
  `Version` 0.04 obu programów, bity E, okno startowe z ikony (zamknięte `breaktask`), gra z ikony (AutoPlay) +
  Esc Esc, gra z Shella + F10 (`user/bug001`: txt, bmp, bin; WarpReport `VERSION=BattleTech-0.04`, Esc bez wysyłania)
  + Esc Esc; odświeżanie 59,9 Hz; procesów gry po teście 0; `Avail FLUSH` przed / po: +80 B.
- Do sprawdzenia przez użytkownika: odsłuch, sterowanie dwóch graczy; błędy zgłasza F10.

## Decyzje

- D1 (3.12.2026, użytkownik): nazwa wydania **`BattleTech`** (szuflada, ZIP, programy `BattleTech` /
  `BattleTechNative`, teksty `BattleTech_release*.txt`), klucz WARP HUB `battletech`.
- D2 (3.12.2026, użytkownik): ROM USA, NTSC 60 Hz; VBlank gry z vsync ekranu Warpa (obraz 59,95 Hz), jak SoR2.
- D3 (3.12.2026, użytkownik): **dźwięk drogą A** – nagrania + Paula.
- D4 (3.12.2026, użytkownik): licencja **GPL 2**.
- D5 (3.12.2026, użytkownik, przekazane przez koordynatora warphub-50): **sterowanie DUAL START „tak samo jak
  Streets of Rage”** – dwóch graczy jak w SoR2: `CONTROL=` / `CONTROL2=` (`KEYBOARD`, `JOY`, `CD32`, gracz 2 też `OFF`),
  dwa joysticki (gracz 2 w porcie myszy) albo joystick + klawiatura, okno startowe w dwóch kolumnach z nazwami akcji
  BattleTech. Kod: SoR2 `port/amiga/native/main_native.c`, `launcher/launcher.c`; opis `MegaDrive_PORTING.md` 12.3.
- D6 (stała zasada użytkownika, potwierdzona przez koordynatora 3.12.2026): **nagrania tylko w pełnej paczce** (`private/` → RP4), nigdy w `releases/` ani na GitHubie; w publicznym ZIP-ie pusta szuflada `sounds/` z `ReadMe.txt`, jak SoR2.
- D7 (3.12.2026, użytkownik, przez koordynatora): **(b) prawdziwy cień / podświetlenie w szybkim rendererze.**
  Wymagania: tryb porównania z `md_render_frame_ref` / `vdp_ref.c` (cień liczony prawdziwie, nie `out & 63`) –
  0 różnic; pomiar kosztu na Amidze (blokada, `titles` przed testem); gdy za wolno – zgłosić z liczbami, decyzja
  użytkownika. Kod we wspólnym `md/`, do przeniesienia do Ranger X.
