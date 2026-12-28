# MaturaBank

Bank zadań maturalnych: `data/` (kanoniczny JSON) → `src/maturabank/site.py` → statyczna strona w `dist/`.

Zacznij od `docs/stan-projektu.md`, a zakres i etapy sprawdzaj w `docs/specyfikacja.md`. Przed zmianą architektury przeczytaj `docs/decyzje.md` i dopisz tam nowe decyzje.

## Polecenia
- Środowisko: `.venv`, instalacja `pip install -e ".[dev]"`
- `maturabank validate`, `pytest -q`, `ruff check .`, `ruff format .`
- Po zmianie `models.py`: `maturabank schema`. Po zmianie `extract.py` lub `taxonomy.json`: `maturabank ingest`.

## Zasady
- Nie zgaduj danych. Brak informacji to `null`, a nie szacunek.
- Nie dodawaj treści zadań ani PDF-ów do repozytorium.
- Nie ustawiaj `human_verified`. Może to zrobić tylko człowiek po porównaniu z PDF-em.
- Pobieraj tylko z oficjalnych stron i tylko wtedy, gdy zezwala na to `robots.txt`.
- Pola `official` powstają z importu. Ręcznie poprawiaj tylko `community` i ustaw wtedy `basis: "manual"`.
- Identyfikatory i adresy opublikowanych zadań są trwałe.
- Teksty na stronie i dokumentacja są po polsku, a kod, schematy i identyfikatory po angielsku.
