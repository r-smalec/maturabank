# Specyfikacja techniczna

Zastępuje brakującą dalszą część pierwotnej specyfikacji. Opiera się na sekcjach 0.1–0.16, zwłaszcza na liście z 0.16. Zaakceptowana przez właściciela 2026-12-28.

## 1. Zakres danych
- Przedmioty: fizyka, matematyka, chemia i biologia.
- Lata: od 2005. Terminy: główny, dodatkowy, poprawkowy. Arkusze próbne i diagnostyczne CKE są oznaczone osobno i domyślnie ukryte w wynikach.
- Źródła: tylko oficjalne strony CKE i OKE, z poszanowaniem `robots.txt`.
- Publikujemy fakty i odnośniki, bez treści zadań, rysunków i PDF-ów.

## 2. Model danych
Istnieją: przedmiot, taksonomia, arkusz, dokument, zadanie z częścią `official` i `community`. Do dodania:

| Pole | Wartości | Skąd |
|---|---|---|
| `official.facility` | 0–1 albo `null` | wskaźnik łatwości ze sprawozdania CKE, z adresem i stroną |
| `community.difficulty` | łatwe, średnie, trudne albo `null` | wyliczane z `facility`, nigdy zgadywane |
| `community.task_type` | zamknięte, obliczeniowe, wyjaśnij lub uzasadnij, rysunek lub wykres, inne | reguły i ręczna poprawka |
| `community.current_curriculum` | tak, nie, `null` | porównanie z obowiązującymi wymaganiami |
| `session` | `main`, `additional`, `retake`, `trial` | arkusz |
| `cover_date` w publicznym JSON | data | już jest w bazie |

Progi trudności: łatwe od 0,70, średnie od 0,50, trudne poniżej 0,50. Przed wdrożeniem trzeba je porównać ze skalą używaną w sprawozdaniach CKE.

Zmiana, która psuje zgodność, wymaga nowej wersji API (`/api/v2/`). Identyfikatory zadań są niezmienne.

## 3. Import i jakość
1. Pobranie, odczyt, uzgodnienie arkusza z zasadami oceniania, klasyfikacja, zapis JSON.
2. Import przerywa pracę, gdy różnią się listy zadań albo nie zgadza się suma punktów.
3. Skany bez warstwy tekstowej są przepisywane ręcznie, bez zgadywania przez OCR.
4. Polecenie `maturabank review` pokazuje rekordy do sprawdzenia, od najmniej pewnych: źródła niezgodne, temat z sąsiednich zadań, wiele zagadnień naraz.
5. Człowiek potwierdza rekord, a historia zmian w Git pokazuje, kto i kiedy to zrobił.

## 4. Serwer MCP (`maturabank-mcp`)
Lokalny, tylko do odczytu, korzysta z tych samych plików JSON. Narzędzia:
- `search_tasks`: temat, lata, formuła, punkty, trudność, typ, limit
- `get_task`: pełny rekord z odnośnikami
- `list_topics`: taksonomia z liczbą zadań
- `build_task_set`: temat, liczba zadań lub suma punktów; zwraca zestaw w Markdown lub JSON

Każda odpowiedź zawiera źródło, status weryfikacji i informację, że klasyfikacja nie pochodzi od CKE. Gdy zadań jest za mało, serwer podaje, ile znalazł, i nie uzupełnia listy.

## 5. MaturaBank API
Statyczne pliki JSON na GitHub Pages: wszystkie zadania, podział na działy i arkusze, taksonomia, schematy. Bez serwera i opłat. API z filtrowaniem po stronie serwera powstanie dopiero wtedy, gdy ktoś będzie go potrzebował.

## 6. Etapy

| Etap | Zakres | Ukończony, gdy |
|---|---|---|
| 1 | Baza i portal, fizyka 2015–2026 | gotowe lokalnie |
| 2 | Publikacja na GitHub Pages | gotowe: https://r-smalec.github.io/maturabank/ |
| 3 | Data w JSON, typ, trudność, filtry | każda trudność ma źródło, a typ sprawdzono na próbce 50 zadań |
| 4 | Serwer MCP | asystent wyszukuje zadania i podaje poprawne odnośniki |
| 5 | Fizyka 2005–2014 (gotowe bez 2006) i terminy dodatkowe | punkty w każdym arkuszu się sumują, braki są wypisane |
| 6 | Matematyka, termin główny 2005–2026 (gotowe bez 2006) | punkty w każdym arkuszu się sumują, strona nie zależy od przedmiotu |
| 7 | Chemia i biologia, termin główny 2005–2026 (gotowe bez 2006) | punkty w każdym arkuszu się sumują, każde wymaganie ma zagadnienie |

## 7. Poza zakresem
Treść i rozwiązania zadań, konta użytkowników, reklamy, śledzenie, symulacje i prowadzenie lekcji. Tym zajmuje się osobny asystent, który korzysta z bazy.
