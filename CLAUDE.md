# BattleTech na Amigę 68060 (kod 68000 z Mega Drive, sposób C)

@C:/Workprojects/AmigaGAMES/PORTING_PLAN.md
@C:/Workprojects/AmigaGAMES/AmiAgent/AMIAGENT.md

**Zanim zaczniesz, przeczytaj w całości `C:\Workprojects\AmigaGAMES\MegaDrive_PORTING.md`:**
- sprzęt Mega Drive;
- sposób C pod mmu.library;
- renderer VDP;
- dźwięk;
- F10 i wydanie;
- rozdział 0 „Szybki start”;
- rozdziały 9–12: RoboCop, Contra, Ranger X, **Streets of Rage 2 i poprawki ze zgłoszeń**.

Potem przeczytaj dziennik najnowszego portu: `C:\Workprojects\AmigaGAMES\Streets of Rage 2\docs\PORTING.md`. To jest port z ROM-em USA, 60 Hz i dwoma graczami, tak jak tutaj.

Zgłoszenia błędów obsługuje `C:\Workprojects\AmigaGAMES\MegaDrive_REPORT.md`.

To szósty port z Mega Drive. Wcześniej były Urban Strike, RoboCop, Contra, Ranger X i SoR2.

**Kopiuj działający kod z SoR2** (`Streets of Rage 2\`). Ma wszystkie poprawki wspólnego kodu:
- rejestr wersji, okno VDP, pauzę bez vsync, frameskip, MOVE16, maskę `v>>6` i DMA wypełniania;
- model linii i renderer wzorcowy `md/vdp_ref.c`;
- kod w RAM-ie z `CacheClearU()`;
- szybką drogę dla:
  - H32 ze środkowaniem;
  - przewijania co linię, co 8 linii i co 2 kolumny w planach A i B;
  - cienia (bez efektu);
- zachowane plany;
- dwóch graczy i okno startowe w dwóch kolumnach;
- sprawdzenie pamięci przed startem;
- WarpReport.

Zmieniaj tylko to, co zależy od gry.

Ogólne zasady, sprzęt, maszyny testowe, procedury i wydanie opisuje `PORTING_PLAN.md`. Gdy ten plik mówi coś innego niż plan, obowiązuje ten plik. Różnicę zapisz w `docs/PORTING.md`, w sekcji „Decyzje”.

### Nazwa wydania (użytkownik potwierdza ją w fazie 0)

- **Nazwa krótka: `BattleTech`.** Ma 10 znaków, więc `BattleTech_release_en.txt.info` ma dokładnie 30 znaków, a to jest limit.
  - Szuflada i ZIP: `BattleTech`.
  - Programy: `BattleTech` (okno startowe) i `BattleTechNative` (gra).
  - Teksty: `BattleTech_release*.txt`.
- **Klucz WARP HUB:** `battletech`.
- **Zgłoszenia:**
  - przedrostek wersji `BattleTech-<v>`;
  - przedrostek dopisuje do `Amiga_GameSerwer/protocol.py` koordynator, tylko na słowo użytkownika.
- **Repo (propozycja):** `cizar-szymon/Amiga_Game_BattleTech`.
- **Agent:** nazwa w blokadach `lock.py` to `battletech`.

---

## Cel

- **Gra:** BattleTech z Mega Drive na Amigę z kartą Warp.
  - Pełny tytuł prawdopodobnie „BattleTech: A Game of Armored Combat”, Extreme Entertainment Group, 1994.
  - Tytuł i autorów potwierdź na ekranie tytułowym, na PC.
- **Sprzęt docelowy:**
  - **68060**;
  - obraz przez RTG Warpa;
  - kod gry 68000 wykonywany **natywnie** (sposób C).
- **ROM USA (NTSC, 60 Hz):**
  - obraz Warpa (HDMI) ma 60 Hz, więc VBlank gry bierze się z odświeżania ekranu przez vsync;
  - tak samo jak w Contrze, Ranger X i SoR2.
- **Cel wydajności:**
  - pełne tempo, każda klatka;
  - gra jest widokiem z góry z przewijaniem w wielu kierunkach;
  - **mierz, nie zakładaj**.

---

## ROM (odczytany 3.12.2026)

| Pole | Wartość |
|---|---|
| Plik | `private/rom/Battletech.bin` (zwykły BIN); skopiuj go pod krótką nazwą, np. `private/rom/btech.md`, a oryginał zostaw |
| Rozmiar | 2 097 152 B (**2 MB**), jak w SoR2; ROM `$000000–$1FFFFF`, RAM `$FF0000–$FFFFFF`, **bez SRAM** |
| Nagłówek | `SEGA GENESIS`, `(C)T-22 1994.JUL`; nazwa japońska „EXTREME BATTLETECH”, zagraniczna „BATTLETECH”; numer `GM T-22066 -00` |
| Region | `U` (USA, NTSC) |
| I/O | `J` (pad 3-przyciskowy) |
| Suma w nagłówku | `$8103`, zgadza się z obliczoną. **Czy gra ją sprawdza: ustal** |
| CRC32 | `409E5D14` |
| MD5 | `0e086b6f7a4e98ba909c2c7e6ae8fa80` |
| SHA-1 | `ee22ae12053928b652f9b9f513499181b01c8429` |

Do zrobienia:
- porównać ROM z DAT-em No-Intro (DAT pobiera użytkownik) i zapisać wynik w `docs/PORTING.md`.

**ROM jest prywatny:**
- trzymaj go tylko w `private/rom/` (ten katalog jest w `.gitignore`);
- ROM nigdy nie trafia do gita, do `releases/` ani na publiczny GitHub;
- pełna paczka z ROM-em idzie tylko na prywatny serwer RP4.

### Pierwsze obserwacje (przegląd bajtów 3.12.2026, potwierdź je)

**Wektory**
- SSP `$FFFFFFFC`, PC `$200`.
- Kod startowy pod `$200` jest standardowy Segi: `tst.l $A10008`, `tst.w $A1000C`, potem zapis `SEGA` do TMSS przez rejestr.
- **VBlank (poziom 6) → `$1FE54`**, krótki:
  ```
  addq.l #1,$FFFF0004
  jsr    $16388
  rte
  ```
  Licznik klatek jest w `$FFFF0004`. Całą pracę VBlanku robi procedura `$16388`.
- **HBlank (poziom 4) → `$1FE62` = samo `RTE`.**
- Pozostałe przerwania i TRAP #1–#15 → `$1FE50` / `$1FE52`, czyli `RTE`.
- Line A i Line F → `$1FE4A` = `nop; bra *-2`, czyli pętla bez końca.
- **Wyjątki 2–9 (bus error, address error, illegal, dzielenie przez zero, CHK, TRAPV, privilege, trace) mają wektory `$0220800C`…`$0920800C`, a TRAP #0 `$00208008`.**
  - Starszy bajt to numer wektora, a adres 24-bitowy to `$20800C` / `$208008`. To obszar za 2 MB ROM-u (`$200000+`), czyli prawdopodobnie zestaw deweloperski albo debugger.
  - Na konsoli taki wyjątek skacze w pustą przestrzeń.
  - Na PC i na Amidze trzeba takie wejście łapać (mapowanie MMU `$200000–$3FFFFF`) i wypisać, skąd przyszło.

**Surowe trafienia (`rom_scan.py`)**

| Co | Trafienia | Wniosek |
|---|---|---|
| VDP dane | 249 | |
| VDP sterowanie | 153 | |
| **licznik HV `$C00008`** | **1** | ustal, do czego służy |
| PSG `$C00011` | 0 | |
| **YM2612 `$A04000`** | **0** | 68k nie pisze do YM wprost |
| **RAM Z80** | **37** (zakres 106) | **sterownik dźwięku prawdopodobnie na Z80**, odwrotnie niż w SoR2 |
| żądanie magistrali Z80 | 11 | |
| reset Z80 | 4 | |
| rejestr wersji | 1 | |
| pady `$A10003` / `$A10005` | 0 abs.l | gra czyta je przez rejestr, ustal procedurę |
| `MOVE #imm,SR` | 4 | |
| `RTE` | 4 | |
| `STOP` | 0 | |
| `TAS` | 158 (surowe) | |

Napisów sterownika dźwięku (GEMS, SMPS, Mucom…) w ROM-ie nie ma. Ustal, jaki to sterownik.

---

## Jak pracować – w skrócie

1. **Faza 0** według `MegaDrive_PORTING.md`, rozdziały 7 i 9–12.
   - Narzędzia skopiuj z `Streets of Rage 2\tools\` (i `tools\analysis\`): `rom_header.py` (z `PYTHONIOENCODING=utf-8`), `rom_scan.py`, `scan_full.py`, `scan_absw.py`, `find_rom_bytes.py`, `compare_ram.py`, `mame_lua/`.
   - **Mapę kodu rób z pokrycia wersji PC (`US_PCCOV`), nie z Ghidry.**
2. **Faza 2 (PC):**
   - Skopiuj `Streets of Rage 2\md\` i `port\pc\` (Musashi, Z80, Nuked-OPN2 z kolejką zapisów, SDL2).
   - Konsola NTSC: rejestr wersji `$A0`, 60 Hz.
   - Wzorce: MAME i `md/vdp_ref.c`. Opcje PC jak w SoR2: `US_CHECK_LINES`, `US_VDPSTATS`, `US_PCCOV`, `US_PCHIST`, `US_CALLERS`, `US_CTDUMP`, `US_SCRIPT_FILE`, `US_WAV`.
3. **Faza 3 (Amiga):**
   - Skopiuj `Streets of Rage 2\port\amiga\` (`native/`, `launcher/`, `version.h`).
   - Dopasuj punkty z tabeli niżej.
   - **Usuń wszystkie zapisy RAM-u SoR2 z `main_native.c`** (`grep 0x00FF`, `gram_base[`).
   - Testuj najpierw w WinUAE, potem na prawdziwych Amigach.
4. **Fazy 4–5:**
   - optymalizacja według pomiarów na prawdziwej Amidze;
   - wydanie jak w SoR2: `tools/make_release.sh`, `make_zip.py` (programy z bitem E), `push_public.sh`;
   - teksty w `docs/release/amiga`, po polsku, angielsku i niemiecku;
   - ikona z kadru gry i szuflada WARP;
   - WARP HUB i RP4 robi koordynator;
   - `WarpReport` w szufladzie gry.

Każdy krok kończ sprawdzeniem i wpisem w `docs/PORTING.md`.

Na Amigach:
- używaj blokad `lock.py` z nazwą `battletech`;
- **przed testem sprawdź `titles`**: nie zatrzymuj programów użytkownika i nie rób przy nich testów, które mogą wywrócić system (np. zajęcie pamięci);
- po testach sprawdź pamięć `Avail FLUSH` przed i po: różnica ma być 0.

Commity tylko lokalne. Push, WARP HUB i RP4 tylko na prośbę użytkownika, przez koordynatora.

---

## Faza 0 – rzeczy do ustalenia w tej grze

1. **Repo.** Katalog ma na razie tylko `private/rom/`.
   - `.gitignore`: `private/`, `build/`, `__pycache__/`, `/*.md` poza `CLAUDE.md` i `README.md`, `*.bin`, `*.gen`.
   - `.gitattributes`: `releases/** -text`.
   - Zrób `git init` i pierwszy commit **bez ROM-u**. Przed commitem sprawdź `git status` i `find_rom_bytes.py --git`.
2. **PC:** uruchom ROM w Musashi jako konsolę NTSC.
   - Zrzuty co 100 klatek.
   - Przejście: logo → tytuł → menu → pierwsza misja.
   - Sprawdź, czy gra liczy sumę ROM-u. Przy łatkach trzeba ją wtedy wyłączyć, także w stronie-cieniu `$0–$FFF`.
3. **Wyjątki:** łap wejścia na `$20800C` / `$208008` i na pętlę `$1FE4A`. Bez tego błąd portu cicho zawiesi grę.
4. **Czekanie na klatkę:**
   - pętle na liczniku `$FFFF0004` albo na fladze ustawianej w `$16388`;
   - próbkowanie `US_PCHIST`;
   - kto woła i z jakim krokiem: czy logika idzie co klatkę, czy co 2 klatki.

   Łatka: `jsr` do HAL w miejscach czekania.
5. **Licznik HV (1 odwołanie):** ustal, czy to miernik obciążenia, czekanie na linię wiązki (Ranger X: łatać jako 1 VBlank), czy efekt w trakcie klatki.
6. **Tryby VDP w PEŁNYM przejściu gry** (`US_VDPSTATS=1` → `[slowpath]`, `MegaDrive_PORTING.md` 12.2):
   - wszystkie misje, mapy, odprawy, ekrany końcowe;
   - H40/H32, V28/V30;
   - przewijanie co linię / co 8 linii / co 2 kolumny (który plan);
   - okno (HUD);
   - cień / podświetlenie;
   - liczba sprite'ów na linię.

   Do przejścia całej gry przyda się nieśmiertelność albo wybór misji, jak `US_SOR2_GOD` / `US_SOR2_BOT`.
7. **Skan wykonanego kodu:**
   - zapisy do A7;
   - instrukcje uprzywilejowane, `TAS`, `MOVEP`;
   - **kod wykonywany z RAM-u** (`[ramexec]`);
   - pętle opóźniające (PAL);
   - instrukcje, których 060 nie ma (`scan_060_unimpl.py`).
8. **Dźwięk:**
   - Znajdź, gdzie leży program Z80 i jak 68k go ładuje (`cmpi.b #$C3`, kopia do `$A00000`).
   - Znajdź, jak 68k wysyła komendy (skrzynka w RAM-ie Z80? `US_CALLERS` na procedurze wysyłki) i tablicę utworów i efektów. Najlepiej z ekranu testu dźwięku albo z opcji.
   - Ustal, czy Z80 czyta ROM przez bank (próbki).
   - **Decyzja użytkownika:**
     - **droga A:** nagrania + Paula, jak we wszystkich dotychczasowych portach; nagrania rób każde w osobnym procesie;
     - **droga B:** wierna emulacja Z80 + YM.
   - Sprawdź zapętlone efekty i komendy, które je kończą (Ranger X `$54`).
9. **Gracze i pady:**
   - Ustal, czy gra ma tryb 2 graczy (BattleTech prawdopodobnie ma współpracę: kierowca + strzelec). Jeśli tak, przenieś sterowanie dwóch graczy z SoR2.
   - Ustal, jakie akcje ma gra: ruch, obrót wieży?, wybór broni, ogień.
   - Okno startowe pokazuje **nazwy akcji tej gry**, a obok klawisz albo przycisk.
10. **Rozpoznanie „trwa rozgrywka”** (dla Esc, F10 i nakładek): miejsce czekania na klatkę albo bajt stanu w RAM-ie. Sprawdź to we wszystkich misjach.
11. **Pamięć:** ustal, ile pamięci Fast gra potrzebuje (ROM 2 MB, nagrania). Wpisz próg do `mem_check()` z SoR2. **Bez MemHog przy otwartych programach użytkownika.**
12. **Decyzje użytkownika** (zapisz je w `docs/PORTING.md`):
    - nazwa `BattleTech`;
    - ROM USA na ekranie 60 Hz;
    - dźwięk: droga A czy B;
    - sterowanie (jeden czy dwóch graczy, joystick + klawiatura);
    - licencja (poprzednie porty: GPL 2);
    - nagrania tylko w pełnej paczce.

**Wyjście z fazy 0:** decyzje zaakceptowane i lista kroków w `docs/PORTING.md`.

---

## Punkty zależne od gry w `port/amiga/native` (do znalezienia na nowo)

| Co | SoR2 (wzór) | BattleTech |
|---|---|---|
| wektor resetu | `$208` | `$200` |
| stos startowy | SSP `0` | SSP `$FFFFFFFC`; sprawdź zapisy do A7 |
| obsługa wyjątków gry | `$200` pętla | `$20800C` / `$208008` poza ROM-em, Line A/F `$1FE4A` – łap je |
| suma kontrolna ROM-u | przechodzi bez łatek | ustal |
| VBlank | `$49A` długi, bajt `$FC4B` | `$1FE54` → `$16388`, licznik `$FFFF0004` |
| czekanie na klatkę | `$1A18` / `$1A4E` | punkt 4 |
| licznik HV | `$1A8A` miernik | 1 odwołanie, punkt 5 |
| kod w RAM-ie | brak | sprawdź |
| dźwięk | sterownik 68k `$40000` (Mucom-MD) | **Z80** (punkt 8) |
| pady | gracz 1 i 2 (`$19CC`) | punkt 9 |
| rozmiar ROM-u | 2 MB | 2 MB |
| teksty (okno, F10, Esc, `$VER`, nazwy plików, WarpReport `GAME=` / `VERSION=`) | `SoR2`, `SoR2Native` | `BattleTech`, `BattleTechNative` |
| przełączniki testowe | `ENV:SoR2AutoPlay` | `ENV:BattleTechAutoPlay` |
| WinUAE | `SoR2_A1200_OS32_net.uae` | skopiuj (`tools/make_uae.py`) i zmień wolumeny |
| `make_zip.py` `EXECUTABLES` | `SoR2`, `SoR2Native`, `WarpReport` | nowe nazwy (inaczej programy bez bitu E) |

---

## Pułapki z poprzednich portów (nie powtarzaj ich)

- **Tryby VDP sprawdzaj w pełnym przejściu gry.** SoR2 wydano z kolumnami drogą wzorcową (147 ms na klatkę), bo przebiegi testowe nie doszły do statku.
- **Zrzuty ekranu:**
  - `shot` AmiAgenta na ekranie gry (8 bit) pokazuje błędny obraz – oceniaj obraz przez `clutshot`;
  - przy vsync rób zrzut klatki w chwili wysłania (`DUMPEVERY`).
- **Start i pauza:** Start w grze to pauza. Do pomiarów używaj `AUTOSTART` + `AUTOPAD` bez Startów.
- **Amiga:**
  - nie wychodź `longjmp` z wyjątku zadania Exec;
  - pauza nie może wstrzymywać sygnału VBlank;
  - kolory 17–19 przenoś na pióra 64–66.
- **Kod w RAM-ie:** po złożeniu kodu przez grę trzeba `CacheClearU()`.
- **Edycja kodu:** zmiany w C rób przez Edit albo przez skrypty `.py` zapisane do pliku.
- **Testy skryptem:**
  - testową grę uruchamiaj w jednej kopii naraz;
  - po teście usuń przełączniki z `ENV:`;
  - **nie używaj `Assign`** (po restarcie Amigi użytkownik dostaje okno „Please insert volume”).
- **Muzyka a efekty:** listę numerów bierz z tablicy w ROM-ie albo z testu dźwięku, nie z nagrań.
- **Duże nagrania:** test paczki rozpakowuj na dysk, nie do `RAM:`.
- **RP4:** pełny ZIP w `private/` buduj tylko na prośbę i zgłoś go koordynatorowi. `make_private` / `push_private` uruchamia koordynator.

---

## Układ katalogów (jak SoR2)

```
Battletech\
  CLAUDE.md, README.md, COPYING, .gitignore, .gitattributes (releases/** -text)
  docs/PORTING.md, docs/release/amiga/    stan, decyzje, pomiary; teksty dla graczy PL/EN/DE
  md/                                     kopia z SoR2 (warstwa Mega Drive)
  game/                                   wiedza o kodzie gry bez bajtów ROM-u (adresy, łatki: btech_game.h)
  port/pc/, port/amiga/native/, port/amiga/launcher/, port/amiga/version.h
  tools/                                  narzędzia z SoR2
  private/                                rom/, analysis/, sounds/, pełne ZIP-y – nigdy w gicie
  releases/amiga/                         wydanie (faza 5)
```

---

## Ryzyka (mierz, nie zgaduj)

- **Wyjątki poza ROM-em** (`$20800C`): błąd portu da skok w pustą przestrzeń, bez komunikatu.
- **Dźwięk na Z80:** nieznany sterownik, ustal go w fazie 0.
- **Przewijanie w wielu kierunkach i duże sprite'y mechów:** koszt renderu, przewijanie co linię / co kolumnę.
- **Dwóch graczy** (jeśli gra ma tryb współpracy): sterowanie przenieś z SoR2.
- **Prawo:** żadnych bajtów ROM-u w repo publicznym ani w wydaniu. Pilnują tego `find_rom_bytes.py --git`, `make_release.sh` i `push_public.sh` z `public_exclude.txt`.
