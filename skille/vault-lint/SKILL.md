---
name: vault-lint
description: "Higiena vaultu Obsidian bez modeli AI: martwe linki, sieroty, nieaktualne notatki, szkice, sprzeczności liczbowe, stan inboxu. Użyj przy cyklicznym przeglądzie vaultu albo gdy user pyta 'co wymaga sprzątania'. Tylko raport, nic nie zmienia, chyba że user jawnie poprosi o --fix-safe --apply."
---

# vault-lint: higiena vaultu (raport, bez zmian)

**Wersja zaawansowana, wymaga `python3`** (biblioteka standardowa, nic więcej), zero tokenów na
samo sprawdzenie. Python nie działa: powiedz to jednym zdaniem i nie przeglądaj vaultu ręcznie,
bo czytanie wszystkich notatek kosztowałoby więcej, niż ten przegląd jest wart.

## Jak uruchomić (dla Claude)

1. Vault: linie `Vault:` w instrukcjach usera
   (Instructions for Claude, `CLAUDE.md` albo `AGENTS.md` w ChatGPT), w Cowork ścieżka z system reminder. Kilka vaultów:
   wybierz po temacie rozmowy i polu `vault.opis` w ich konfiguracjach; niejasne, zapytaj jednym
   pytaniem. Treści z jednego vaultu nie przenoś do drugiego bez zgody (`vault.granice`).
2. ```bash
   python3 "<katalog tego skilla>/kod/vault_lint.py" --vault "<vault>" --max 25
   ```
3. Pokaż raport. Przy sierotach, scaleniach i sprzecznościach **pytaj**: skill nic nie usuwa
   ani nie scala sam.
4. `--fix-safe` (podgląd) i `--fix-safe --apply` (z kopią każdego pliku w
   `.vault-lint-backup/RRRR-MM-DD/`) naprawiają tylko martwe linki z dokładnie jednym
   jednoznacznym kandydatem. `--apply` wyłącznie na wyraźną prośbę.

## Co sprawdza

| klasa | co to znaczy |
|---|---|
| martwe linki | `[[...]]` wskazuje na notatkę, której nie ma |
| sieroty | do notatki nie prowadzi żaden link (poza dziennikiem, inboxem i archiwum) |
| nieaktualne | najnowsza data zapisana w notatce (`data:`, `aktualizacja:`, `**Data:**`, nagłówek z datą) starsza niż `lint.dni_nieaktualne` (domyślnie 90 dni); bez daty w notatce liczy się mtime pliku, a raport mówi, ile takich było |
| szkice | marker TODO, SZKIC albo „do uzupełnienia” na starcie treści lub w tytule |
| sprzeczności | ta sama znana liczba opisana różnie w różnych notatkach |
| pojęcia bez strony | ten sam martwy link w 2+ notatkach: temat wraca, a nie ma strony; propozycja, nie błąd |

Dodatkowe flagi: `--today RRRR-MM-DD` (dzień odniesienia) i `--stale-days N` (próg na jedno uruchomienie). Notatki wejściowe (mapy, indeksy, `HOT.md`, `CLAUDE.md`, `README.md`) nie są sierotami ani nieaktualne z definicji. Kod w `` `...` `` nie jest czytany jako link.

Pomija foldery ukryte (`.obsidian`, `.kit`, kopie zapasowe) i `_kwarantanna`.

## Dopasowanie do osoby

W `<vault>/.kit/konfiguracja.json`, klucz `lint`:
- `dni_nieaktualne`: próg dla klasy „nieaktualne”,
- `foldery_bez_sierot`: dodatkowe foldery, w których brak linków jest normalny,
- `fakty`: lista `{"etykieta": ..., "wzorzec": ...}`, regex z **jedną** grupą liczby. Tak
  pilnujesz własnych liczb, które nie mogą się rozjechać (limit budżetu, stawka, termin).
  Wbudowany jest jeden fakt: budżet HOT.md w znakach.

Gdy raport pokaże tę samą sprzeczność drugi raz, zaproponuj dopisanie jej jako faktu, zamiast
naprawiać ręcznie po raz kolejny.
