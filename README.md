# Tandet-Tale

Fan-made gra inspirowana **Undertale** - walka z Sansem napisana w Pythonie i Pygame. Gra zawiera tryb overworldu, system walki z duszą (SOUL), ataki bossa (kości, Gaster Blastery, platformy, niebieskie kości) oraz dwa zakonczenia: **Pacyfistyczne** i **Zagłady**.

## Gra online (GitHub Pages)

Wersja webowa uruchamiana w przeglądarce przez [pygbag](https://pygame-web.github.io/):

**https://damiantomczyszyn.github.io/Tandet-Tale/**

> Po pierwszym pushu trzeba jednorazowo włączyć GitHub Pages w ustawieniach repo:
> `Settings -> Pages -> Source: GitHub Actions`. Workflow `.github/workflows/deploy.yml` zbuduje i wdroży grę automatycznie przy każdym pushu na `main`.

## Sterowanie

| Klawisz               | Akcja                                     |
|-----------------------|-------------------------------------------|
| `WSAD` / Strzałki     | Ruch w overworldzie i walce               |
| `Z` / `Enter` / Spacja | Potwierdź / kontynuuj dialog              |
| `X`                   | Cofnij w menu walki                       |
| `ESC`                 | Wyjście z gry                             |

## Uruchomienie lokalne

Wymagania: Python 3.10+ oraz Pygame.

```bash
pip install -r requirements.txt
python main.py
```

## Uruchomienie w przeglądarce (lokalnie przez pygbag)

```bash
pip install pygbag
python -m pygbag --ume_block 0 main.py
```

Następnie otwórz `http://localhost:8000` w przeglądarce.

## Struktura projektu

```
.
├── main.py           # Entry point (async, pygbag-compatible)
├── controller.py     # Główna pętla gry i stany (title/overworld/battle/ending)
├── overworld.py      # Eksploracja, NPC, interakcje
├── battle.py         # System walki turowej, menu, HP, paski
├── sans.py           # Sans - sprite, dialogi, stany bossa
├── attacks.py        # Ataki: kości, Gaster Blastery, platformy, mix
├── soul.py           # Dusza gracza (czerwona/niebieska)
├── constants.py      # Kolory, rozmiary, staticzne parametry
├── utils.py          # Fonty, rysowanie tekstu, TypeWriter
├── requirements.txt
├── rpi_vehicle/      # Osobny projekt - kontrola pojazdu RPi
└── .github/workflows/deploy.yml  # Build + deploy na GitHub Pages
```

## Licencja

MIT - zobacz [LICENSE](LICENSE).

Undertale jest własnością Toby Fox. Ten projekt jest niekomercyjnym fan-artem i nie jest powiązany z twórcą oryginalnej gry.
