# Stan projektu

Aktualizuj ten plik na koniec każdej sesji.

## Gotowe (2026-12-28)
- Model danych, JSON Schema, import z PDF, klasyfikacja, CLI, testy.
- Fizyka rozszerzona, termin główny 2015–2026: 14 arkuszy.
- Strona: działy, zagadnienia, zadania, arkusze, wyszukiwarka, zestawy, statyczny JSON.
- CI z publikacją na GitHub Pages i formularze zgłoszeń. CI nie było jeszcze uruchomione na GitHubie.

## Do decyzji właściciela
- Repozytorium GitHub i domena.
- Wklejona specyfikacja kończyła się na sekcji 0.16. Zapowiedzianej dalszej części technicznej nie było. Po jej otrzymaniu trzeba porównać z nią model danych.

## Następne kroki
1. Arkusze 2005–2014. Serwis egzaminy.gov.pl ich nie pokazuje w wyszukiwarce arkuszy (najstarszy to 2015). Do sprawdzenia: archiwalna.oke.krakow.pl.
2. Terminy dodatkowe (czerwiec).
3. Trudność zadań na podstawie wskaźników łatwości ze sprawozdań CKE, a nie zgadywania.
4. Typ zadania (zamknięte lub otwarte). Brakuje tego filtra w wyszukiwarce.
5. Weryfikacja przez człowieka, zaczynając od `basis: sibling_tasks`.
6. Serwer MCP, potem REST API i matematyka.

## Znane ograniczenia
- Zagadnienia odpowiadają wymaganiom, które CKE przypisała zadaniu, więc bywają szersze niż jego treść. Zadanie o II prawie Keplera trafia też do bryły sztywnej, jeśli CKE podaje przy nim moment pędu.
- W 2016 roku, w zadaniu 16, arkusz i zasady oceniania podają różną punktację. Przyjęto arkusz.
- Adresy PDF-ów na egzaminy.gov.pl zawierają skróty i mogą się zmienić. `sha256` pozwala rozpoznać ten sam dokument.
- Pod adresem `<konto>.github.io/maturabank` plik robots.txt nie działa, bo roboty czytają go tylko z głównego adresu domeny. Mapę strony trzeba zgłosić w Search Console.
