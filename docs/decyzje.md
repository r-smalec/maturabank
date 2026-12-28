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
