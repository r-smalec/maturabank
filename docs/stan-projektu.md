# Stan projektu

Aktualizuj ten plik na koniec każdej sesji.

## Gotowe (2026-12-28)
- Model danych, JSON Schema, import z PDF, klasyfikacja, CLI, testy.
- Fizyka, termin główny: poziom rozszerzony 2005–2026 i podstawowy 2005–2014, bez 2006. Razem 32 arkusze.
- Matematyka, termin główny: oba poziomy 2005–2026, bez 2006. Razem 46 arkuszy i 1008 zadań.
- Chemia i biologia, termin główny: poziom rozszerzony 2005–2026 i podstawowy 2005–2014, bez 2006. Razem po 32 arkusze, 1220 zadań z chemii i 1312 z biologii.
- Strona: działy, zagadnienia, zadania, arkusze, wyszukiwarka, zestawy, statyczny JSON.
- CI z publikacją na GitHub Pages i formularze zgłoszeń. Strona: https://r-smalec.github.io/maturabank/ (każde wysłanie `main` publikuje nową wersję).

## Do zrobienia przez właściciela
- Potwierdzić własność w Google Search Console (plik w `src/maturabank/root/` i tag w `home.html`, nie usuwać) i zgłosić mapę strony.
- Uzupełnić opis i tematy (Topics) repozytorium na GitHubie.
- Zdecydować o własnej domenie (opcjonalnie).

## Następne kroki
Etapy i warunki ukończenia opisuje [specyfikacja.md](specyfikacja.md). Etapy 2 (publikacja), 6 (matematyka) oraz 7 (chemia i biologia) są gotowe. Teraz: etap 3 (data, typ, trudność).

Wskazówki:
- Trudność: wskaźniki łatwości ze sprawozdań CKE, a nie zgadywanie.
- Weryfikację przez człowieka zacząć od `basis: content` i `basis: sibling_tasks`.
- Brakuje maja 2006. Nie ma go na egzaminy.gov.pl, oke.wroc.pl (jest tylko sesja zimowa i próbna) ani w sprawdzonych katalogach archiwalna.oke.krakow.pl.
- Klucze z lat 2012–2014 podają standardy wymagań. Można je dodać do `requirements`, ale wymaga to osobnych wzorców.

## Znane ograniczenia
- Zagadnienia odpowiadają wymaganiom, które CKE przypisała zadaniu, więc bywają szersze niż jego treść. Zadanie o II prawie Keplera trafia też do bryły sztywnej, jeśli CKE podaje przy nim moment pędu.
- Zadania formuły 2005 nie mają wymagań, więc wyszukiwarka znajduje je tylko po nazwie zagadnienia.
- Matematyka: w 2018 (podstawowy, zadania 29 i 33) i 2014 (rozszerzony, zadanie 3) klucz podaje inną punktację niż arkusz. Przyjęto arkusz.
- Matematyka: na egzaminy.gov.pl klucze z 2005 roku mają zamienione poziomy, a w 2008 pod nazwą arkusza jest czasem wersja z rozwiązaniami. `sources.json` wskazuje właściwe pliki.
- Klucz z fizyki z 2010 roku (poziom podstawowy) pomija zadanie 3, a zadanie 22.2 oznacza numerem 22.1.
- W fizyce w 2016 roku, w zadaniu 16, arkusz i zasady oceniania podają różną punktację. Przyjęto arkusz.
- W chemii w 2023 roku (formuła 2015), w zadaniu 15, arkusz i zasady oceniania podają różną punktację. Przyjęto arkusz.
- Biologia: trzy zadania nie mają odczytanych wymagań (2017 zadanie 21.1, 2020 zadanie 3.1, 2021 zadanie 8.2). Zagadnienie przejęły od sąsiednich podpunktów.
- Adresy PDF-ów na egzaminy.gov.pl zawierają skróty i mogą się zmienić. `sha256` pozwala rozpoznać ten sam dokument.
- Pod adresem `<konto>.github.io/maturabank` plik robots.txt nie działa, bo roboty czytają go tylko z głównego adresu domeny. Mapę strony trzeba zgłosić w Search Console.
