# MaturaBank – Otwarty Bank Zadań Maturalnych

MaturaBank porządkuje zadania z oficjalnych arkuszy maturalnych według tematów. Wybierasz zagadnienie, na przykład dynamikę albo optykę geometryczną, i dostajesz listę zadań z odnośnikami do właściwej strony arkusza i zasad oceniania.

Serwis nie wymaga konta, nie ma reklam i nie zbiera danych. Publiczny adres pojawi się tutaj po pierwszej publikacji strony.

## Co jest w bazie

<!-- Liczby sprawdza test tests/test_docs.py -->
| | |
|---|---|
| Przedmioty | fizyka, poziom rozszerzony |
| Zadania | 417 |
| Arkusze | 14 (termin główny, formuły 2015 i 2023) |
| Lata | 2015–2026 |
| Uzgodnione automatycznie w dwóch dokumentach | 416 |
| Sprawdzone przez człowieka | 0 |

Nie ma jeszcze arkuszy sprzed 2015 roku, terminów dodatkowych, poziomu podstawowego ani innych przedmiotów. Nie ma też treści zadań: podajemy dane i odnośniki, a treść czytasz w oryginalnym arkuszu.

## Do czego się przydaje

- **Maturzystom:** ćwiczenie jednego zagadnienia na prawdziwych zadaniach z różnych lat.
- **Nauczycielom i korepetytorom:** układanie zestawów, zliczanie punktów, druk i udostępnianie odnośnikiem.
- **Programistom i systemom AI:** gotowe dane w formacie JSON.

## Jak szukać zadań

1. Wejdź w dział na stronie głównej albo wpisz w wyszukiwarce słowo, na przykład „soczewka”.
2. Zawęź wyniki według roku, formuły i liczby punktów.
3. Zaznacz zadania, a potem otwórz „Zestaw”, żeby ustalić kolejność, wydrukować lub udostępnić listę.

## Skąd są dane

Arkusze i zasady oceniania pochodzą z serwisu [egzaminy.gov.pl](https://egzaminy.gov.pl/cke). Numery, punktację i wymagania egzaminacyjne odczytujemy z tych dokumentów. Podział na zagadnienia jest opracowaniem MaturaBank, a nie CKE, i może zawierać błędy.

MaturaBank jest niezależnym projektem open source. Nie jest oficjalnym serwisem Centralnej Komisji Egzaminacyjnej ani Okręgowych Komisji Egzaminacyjnych. Materiały źródłowe pochodzą z oficjalnych publikacji odpowiednich instytucji.

## Jak zgłosić błąd

Na stronie zadania kliknij „Zgłoś błąd” i wypełnij formularz. Potrzebne jest konto GitHub, ale nie trzeba umieć programować.

## Dla programistów

Wymagany jest Python 3.11 lub nowszy.

```
python -m venv .venv
.venv/Scripts/activate        # Linux i macOS: source .venv/bin/activate
pip install -e ".[dev]"
```

| Polecenie | Działanie |
|---|---|
| `maturabank search --topic dynamika --year-from 2023` | wyszukuje zadania, wynik w Markdown lub JSON (`--format json`) |
| `maturabank stats` | pokazuje statystyki |
| `maturabank validate` | sprawdza dane |
| `maturabank ingest` | pobiera PDF-y i odtwarza dane, zachowując poprawki ręczne |
| `maturabank schema` | zapisuje JSON Schema w `schemas/` |
| `maturabank site` | generuje stronę w `dist/` |
| `pytest` | uruchamia testy |

Dane źródłowe leżą w `data/`, a strona publikuje je pod `/api/v1/tasks.json`. Serwer MCP i REST API są zaplanowane, ale jeszcze nie istnieją.

## Licencja

Kod i opracowanie danych MaturaBank są dostępne na licencji [MIT](LICENSE). Licencja nie obejmuje arkuszy, zasad oceniania ani innych dokumentów CKE, do których prowadzą odnośniki.

Stan prac i plan opisuje [docs/stan-projektu.md](docs/stan-projektu.md), a decyzje [docs/decyzje.md](docs/decyzje.md).
