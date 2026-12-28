# Stan projektu

Aktualizuj ten plik na koniec każdej sesji.

## Gotowe (2026-12-28)
- Model danych, JSON Schema, import z PDF, klasyfikacja, CLI, testy.
- Fizyka, termin główny: poziom rozszerzony 2005–2026 i podstawowy 2005–2014, bez 2006. Razem 32 arkusze.
- Strona: działy, zagadnienia, zadania, arkusze, wyszukiwarka, zestawy, statyczny JSON.
- CI z publikacją na GitHub Pages i formularze zgłoszeń. Strona: https://r-smalec.github.io/maturabank/ (każde wysłanie `main` publikuje nową wersję).

## Do zrobienia przez właściciela
- Potwierdzić własność w Google Search Console (plik w `src/maturabank/root/` i tag w `home.html`, nie usuwać) i zgłosić mapę strony.
- Uzupełnić opis i tematy (Topics) repozytorium na GitHubie.
- Zdecydować o własnej domenie (opcjonalnie).

## Następne kroki
Etapy i warunki ukończenia opisuje [specyfikacja.md](specyfikacja.md). Etap 2 (publikacja) jest gotowy. Teraz: etap 3 (data, typ, trudność).

Wskazówki:
- Trudność: wskaźniki łatwości ze sprawozdań CKE, a nie zgadywanie.
- Weryfikację przez człowieka zacząć od `basis: content` i `basis: sibling_tasks`.
- Brakuje maja 2006. Nie ma go na egzaminy.gov.pl, oke.wroc.pl (jest tylko sesja zimowa i próbna) ani w sprawdzonych katalogach archiwalna.oke.krakow.pl.
- Klucze z lat 2012–2014 podają standardy wymagań. Można je dodać do `requirements`, ale wymaga to osobnych wzorców.

## Znane ograniczenia
- Zagadnienia odpowiadają wymaganiom, które CKE przypisała zadaniu, więc bywają szersze niż jego treść. Zadanie o II prawie Keplera trafia też do bryły sztywnej, jeśli CKE podaje przy nim moment pędu.
- Zadania formuły 2005 nie mają wymagań, więc wyszukiwarka znajduje je tylko po nazwie zagadnienia.
- Klucz z 2010 roku (poziom podstawowy) pomija zadanie 3, a zadanie 22.2 oznacza numerem 22.1.
- W 2016 roku, w zadaniu 16, arkusz i zasady oceniania podają różną punktację. Przyjęto arkusz.
- Adresy PDF-ów na egzaminy.gov.pl zawierają skróty i mogą się zmienić. `sha256` pozwala rozpoznać ten sam dokument.
- Pod adresem `<konto>.github.io/maturabank` plik robots.txt nie działa, bo roboty czytają go tylko z głównego adresu domeny. Mapę strony trzeba zgłosić w Search Console.
