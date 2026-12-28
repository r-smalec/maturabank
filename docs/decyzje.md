# Decyzje

## 1. Strona powstaje w Pythonie, nie w Astro (2026-12-28)
Dane, walidacja i CLI są w Pythonie, a strona to kilka szablonów i jeden plik JavaScript. Jinja2 daje statyczny HTML bez drugiego ekosystemu zależności. Do Astro warto wrócić, jeśli przybędzie komponentów interaktywnych.

## 2. Źródłem jest egzaminy.gov.pl (2026-12-28)
Stara strona cke.gov.pl (archiwalna od sierpnia 2026) w `robots.txt` zabrania automatycznego dostępu, a oke.lomza.pl zabrania pobierania PDF-ów. Nowy serwis egzaminy.gov.pl zezwala na dostęp. `fetch.py` zawsze sprawdza `robots.txt` i odmawia pobrania, gdy jest zakaz. Takie pliki trzeba pobrać ręcznie do `.cache/pdf/`.

## 3. Nie publikujemy treści zadań (2026-12-28)
Właściciel projektu zdecydował, że wystarczą dane i odnośniki do oficjalnych dokumentów. Statusu prawnego treści arkuszy nie ustalono. Każdy rekord ma `content_policy: metadata_only`, a PDF-y nie trafiają do repozytorium. Cytujemy wymagania egzaminacyjne w brzmieniu z zasad oceniania.

## 4. Fakty CKE i opracowanie MaturaBank są rozdzielone (2026-12-28)
Każde zadanie ma część `official` (z dokumentów) i `community` (klasyfikacja, trudność, uwagi).

## 5. Klasyfikacja wynika z treści wymagań (2026-12-28)
Wzorce w `taxonomy.json` są porównywane z tekstem wymagań, a nie z kodami, bo ta sama numeracja oznacza w różnych latach co innego. O zagadnieniu decyduje pierwszy pasujący wpis, więc kolejność w pliku ma znaczenie. Gdy zadanie ma tylko wymagania przekrojowe, przejmuje temat pozostałych części (`sibling_tasks`). Ta grupa jest najmniej pewna. Test pilnuje, by każde wymaganie było rozpoznane.

## 6. Status `cross_checked` nie oznacza sprawdzenia przez człowieka (2026-12-28)
Oznacza, że numer i punktacja są zgodne w arkuszu i zasadach oceniania, a suma punktów się zgadza. `human_verified` wolno ustawić tylko po porównaniu z PDF-em przez człowieka.

## 7. Strony zadań mają `noindex` (2026-12-28)
Zawierają tylko metadane. Indeksowane są strony działów, zagadnień z co najmniej 3 zadaniami, arkuszy i informacyjne. Filtry nie tworzą osobnych stron, a adres kanoniczny pomija parametry.

## 8. Adresy zadań są trwałe (2026-12-28)
Identyfikator ma postać `physics-2024-main-f2023-ext-1-2`: przedmiot, rok, termin, formuła, poziom, numer. Nie wolno go zmieniać po publikacji.

## 9. Licencja MIT (2026-12-28)
Obejmuje kod i opracowanie danych MaturaBank. Nie obejmuje dokumentów CKE.

## 10. Arkusze formuły 2005 mają osobny import (2026-12-28)
`extract_legacy.py` czyta arkusze z lat 2005–2014, a `extract.py` pozostał bez zmian dla nowszych. Lata 2007 i 2009–2012 pochodzą z oke.wroc.pl, bo egzaminy.gov.pl ich nie ma (dla brakującego roku serwis bez ostrzeżenia pokazuje arkusze z 2020).
- Zagadnienia przypisał model AI na podstawie treści zadania (`basis: content`). Ówczesne klucze nie podają wymagań z podstawy programowej. Ponowny import zachowuje te przypisania. Zadanie spoza listy zagadnień ma pustą listę.
- W latach 2007 i 2008 zamiast klucza opublikowano arkusz z rozwiązaniami (`kind: solutions`). To kopia arkusza, więc nie potwierdza punktacji. Klucz z 2005 roku podaje punkty w tabeli, której import nie odczytuje jednoznacznie (sprawdza tylko stronę). Zadania z tych lat mają status `extracted`.
- Okładki podają tylko miesiąc i rok, więc `cover_date` ma wartość `null`.
- `scoring_page: null` oznacza, że klucz nie wskazuje miejsca zadania.

## 11. Matematyka ma osobny odczyt wymagań (2026-12-28)
Numery, punkty i strony czyta ten sam kod co w fizyce, ale wymagania są zapisane inaczej, więc odczytuje je `requirements_math.py`.
- Kody zostają w postaci z zasad oceniania: `R` oznacza poziom rozszerzony, `G` gimnazjum, `SP` szkołę podstawową. Do 2020 roku jeden wpis może łączyć kilka wymagań (kody po przecinku) i wtedy zadanie dostaje wszystkie pasujące zagadnienia.
- Wzory w warstwie tekstowej PDF-ów bywają rozbite. Lista `REPAIRS` przywraca ich zapis znany z innych roczników. Nie zmienia sensu wymagań.
- Zadania z lat 2005–2014 oraz dwa nowsze bez podanych wymagań (2016, poziom rozszerzony, zadanie 8 i 2022, poziom rozszerzony, zadanie 5) sklasyfikował model AI na podstawie treści (`basis: content`).
- Identyfikatory zagadnień muszą być różne we wszystkich przedmiotach, bo wspólna wyszukiwarka filtruje po nich.
- `maturabank site`, `validate`, `stats`, `search` i `ingest` domyślnie obejmują wszystkie przedmioty.

## 12. Chemia i biologia mają wspólny odczyt zasad oceniania (2026-12-28)
Arkusze czyta ten sam kod co w fizyce, a zasady oceniania z lat 2015–2026 `requirements_science.py`. Podpunkty bywają tam oznaczone samym numerem (`1.1. (0–1)`), a wymaganie to punkt pod nazwą działu.
- `requirements[].text` zawiera nazwę działu i punkt, na przykład `Metabolizm, Fotosynteza: …`. Bez działu ten sam punkt bywa niejednoznaczny. Wymagań ogólnych (umiejętności) nie zapisujemy.
- Jeśli zasady podają wymagania raz dla całego zadania, dostają je wszystkie podpunkty (w biologii w 2015 roku tak jest wszędzie, w innych latach i w chemii przy części zadań). Zagadnienia podpunktów są wtedy szersze niż ich treść.
- W niektórych miejscach warstwa tekstowa PDF-a miesza tekst sąsiednich kolumn. Lista `STRAY` usuwa te wtręty i nie zmienia samych wymagań.
- Zadania z lat 2005–2014 sklasyfikował model AI na podstawie treści (`basis: content`), tak jak w fizyce i matematyce.
