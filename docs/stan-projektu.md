# Stan projektu

Aktualizuj ten plik na koniec każdej sesji.

## Gotowe (2026-12-28)
- Model danych, JSON Schema, import z PDF, klasyfikacja, CLI, testy.
- Fizyka rozszerzona, termin główny 2015–2026: 14 arkuszy.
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
- Weryfikację przez człowieka zacząć od `basis: sibling_tasks`.
- Arkusze 2005–2014: wyszukiwarka arkuszy egzaminy.gov.pl ich nie pokazuje (najstarszy to 2015). Do sprawdzenia: archiwalna.oke.krakow.pl.

## Znane ograniczenia
- Zagadnienia odpowiadają wymaganiom, które CKE przypisała zadaniu, więc bywają szersze niż jego treść. Zadanie o II prawie Keplera trafia też do bryły sztywnej, jeśli CKE podaje przy nim moment pędu.
- W 2016 roku, w zadaniu 16, arkusz i zasady oceniania podają różną punktację. Przyjęto arkusz.
- Adresy PDF-ów na egzaminy.gov.pl zawierają skróty i mogą się zmienić. `sha256` pozwala rozpoznać ten sam dokument.
- Pod adresem `<konto>.github.io/maturabank` plik robots.txt nie działa, bo roboty czytają go tylko z głównego adresu domeny. Mapę strony trzeba zgłosić w Search Console.
