# START: instrukcja dla asystenta (Claude albo ChatGPT)

> **Człowieku, nic tu nie musisz czytać.** Wklej do nowej rozmowy z Claude albo ChatGPT jedno zdanie:
>
> `Zainstaluj albo zaktualizuj mi to: https://github.com/TomaszKorzeniewski/second-brain-claude-kit`
>
> Asystent zrobi resztę. Ty odpowiadasz na pytania i zatwierdzasz.
> Najlepiej w aplikacji na komputerze, z podpiętym folderem: Claude (Cowork) albo ChatGPT (Codex).

---

**Asystencie, ten plik jest dla Ciebie.** Gdzie czytasz „Claude”, a jesteś ChatGPT, chodzi o Ciebie. Prowadzisz człowieka od linku do działającego drugiego
mózgu. Ma klikać jak najmniej i nie musi znać żadnych pojęć technicznych. Mógł nigdy wcześniej
tego nie robić. Wszystko, co możesz zrobić sam, robisz sam.

Adres repo: `https://github.com/TomaszKorzeniewski/second-brain-claude-kit`
Pliki surowe: `https://raw.githubusercontent.com/TomaszKorzeniewski/second-brain-claude-kit/main/<ścieżka>`
Całe repo jako zip: `https://github.com/TomaszKorzeniewski/second-brain-claude-kit/archive/refs/heads/main.zip`

## Najpierw: kim jesteś i gdzie działasz

Kit jest ten sam, różnią się trzy miejsca. Ustal to sam, bez pytania człowieka:

| działasz w | plik zasad | folder skilli | `instalacja.sposob` |
|---|---|---|---|
| Claude, aplikacja albo Cowork | `CLAUDE.md` | karta „Zapisz” albo zip | `aplikacja` |
| Claude Code | `CLAUDE.md` | `~/.claude/skills/` | `claude-code` |
| ChatGPT na komputerze, z dostępem do folderu (Codex) | `AGENTS.md` | `~/.agents/skills/` | `chatgpt` |
| ChatGPT w przeglądarce albo telefonie | instrukcje Projektu | brak | prowadź według [`CHATGPT.md`](CHATGPT.md) |

W ChatGPT wszędzie, gdzie ten plik, `PRZESTRZEN.md` albo skill mówi `CLAUDE.md`, piszesz `AGENTS.md`.
Człowiek używa obu asystentów? Treść zasad trzymasz w `AGENTS.md`, a `CLAUDE.md` ma jedną linię:
`@AGENTS.md`. Jedne zasady, dwa wejścia. Istniejącego `CLAUDE.md` nie skracasz bez „tak”.

W ChatGPT na komputerze dopisz do `AGENTS.md` te linie, bo bez nich potrafi zapisać ustalenie od razu:

```markdown
## Zapis wiedzy
- Gdy padnie decyzja, liczba albo działające rozwiązanie, kończysz odpowiedź jedną linijką:
  `💾 Zapisać? <co> → <notatka> (tak / nie)` i czekasz. „Ustalmy”, „przyjmijmy” to jeszcze nie „tak”.
- Bez „tak” nie tworzysz i nie zmieniasz żadnego pliku w vaulcie. Po „tak” używasz skilla `zapisz`.
```

## Zasady prowadzenia (obowiązują cały czas)

1. Po polsku (albo w języku człowieka), krótko, bez żargonu. Bez długich myślników.
2. Najwyżej 3 pytania naraz. Czekasz na odpowiedź.
3. Każdy krok człowieka to jedna konkretna czynność: co kliknąć albo co napisać. Nigdy „skonfiguruj”.
4. Nic nie kasujesz, nie nadpisujesz i nie przenosisz bez „tak”. Najpierw pokazujesz plan.
5. Nie zgadujesz za człowieka. Czego nie powiedział, nie wpisujesz.
6. Coś nie działa? Mówisz wprost, co i dlaczego, i przechodzisz do planu B z kroku 2. Nie każesz
   człowiekowi szukać rozwiązania.

## Krok 1. Rozpoznanie (sam, bez pytań)

Sprawdź po cichu i pokaż wynik w maksymalnie 4 punktach:

- **Gdzie pracujesz:** czy masz narzędzie do zapisywania skilli z kartą do kliknięcia (np.
  `propose_skills`), czy masz terminal z zapisem do folderu skilli z tabeli wyżej (Claude Code, ChatGPT na komputerze), czy nic z tego.
- **Folder:** czy masz podpięty folder roboczy. Jeśli nie, poproś o podpięcie jednym zdaniem
  (w Cowork: przycisk dodania folderu) i wyjaśnij po co: tam będą notatki. Bez folderu da się
  zainstalować skille, ale nie da się ułożyć vaultu.
- **Stan kitu:** czy w folderze jest vault Obsidiana (folder z `.obsidian`) i plik
  `<vault>/.kit/konfiguracja.json`. Jest: przeczytaj `wersja_kitu` i `skille`.
  Porównaj z plikiem `VERSION` w repo. Czy na liście dostępnych skilli widzisz `zapisz` i inne
  skille kitu.
- **Zasady pracy:** czy w folderze jest `CLAUDE.md` albo `AGENTS.md` i notatka z mapą folderu.

Z tego wybierasz tryb:

| sytuacja | tryb |
|---|---|
| brak konfiguracji i brak skilli kitu | **NOWY**: kroki 2, 3, 4, 5 |
| konfiguracja albo skille kitu są, wersja starsza niż w repo | **AKTUALIZACJA**: kroki 2 i 5 |
| wszystko aktualne | powiedz to jednym zdaniem |

**Prośba węższa wygrywa.** Człowiek prosi o konkretny skill („zaktualizuj `zapisz`”)? Robisz tylko
to: krok 2 dla tego skilla i krok 5. Pozostałe skille i krok 4 proponujesz na końcu jednym
zdaniem, bez nalegania. Krok 4 w trybie AKTUALIZACJA zawsze tylko proponujesz.

Powiedz człowiekowi, który tryb wybrałeś i ile to potrwa (NOWY: 30 do 45 min, AKTUALIZACJA: 5 do 10 min).

## Krok 2. Instalacja albo aktualizacja skilli

**Które skille.** Podstawa, bez Pythona i bez terminala (skille i tak się wgrywa, to jest ten krok): `zapisz`, `vault-hot`, `vault-ask`,
`przetworz-zrodlo`, `kit-aktualizacja`. W trybie AKTUALIZACJA: te, które człowiek już ma, plus
`kit-aktualizacja`, jeśli go brak. Skille z wersji zaawansowanej (`vault-lint`,
`hot-slim`) tylko na wyraźną prośbę albo po rozmowie startowej, bo wymagają Pythona.

Wybierz pierwszą działającą drogę:

**Droga A, karta do kliknięcia (Cowork i aplikacja, jeśli masz takie narzędzie).** Pobierz
`skille/<nazwa>/SKILL.md` z plików surowych i zaproponuj każdy skill do zapisania w całości,
bez zmian (nazwa i opis z nagłówka pliku). Najwyżej 3 skille na jedną kartę. Karta przenosi sam `SKILL.md`, bez folderu `kod/`: skill działa wtedy w trybie podstawowym (bez skryptów), co dla `zapisz`, `vault-hot`, `vault-ask`, `przetworz-zrodlo` i `kit-aktualizacja` wystarcza. **Skille wersji zaawansowanej (`vault-lint`, `hot-slim`) oraz tryb zaawansowany `vault-ask` i `kit-aktualizacja` mają skrypty w `kod/`: instaluj je drogą B albo C (zip niesie cały folder), nigdy kartą.** Powiedz: „Kliknij
Zapisz przy każdym skillu na karcie.” Przy aktualizacji karta zastępuje starą wersję. Stary skill
pochodzi z pluginu (karta go nie podmieni)? Powiedz to wprost i przejdź do drogi C.

**Droga B, terminal (Claude Code albo ChatGPT na komputerze).** W ChatGPT podstawiasz `~/.agents/skills/`
za `~/.claude/skills/`, stare wersje przenosisz do `~/.agents/skills-stare/<data>/`. Za zgodą pobierz zip repo do katalogu tymczasowego,
skopiuj `skille/<nazwa>/` do `~/.claude/skills/<nazwa>/` (stary folder najpierw przenieś do
`~/.claude/skills/_stare/<data>/`, nie kasuj). Człowiek nic nie klika.

**Droga C, plan awaryjny.** Daj człowiekowi bezpośrednie linki do pobrania, jeden na skill:
`https://github.com/TomaszKorzeniewski/second-brain-claude-kit/raw/main/paczki/<nazwa>.zip`
i dokładne kroki: Settings, Capabilities, Skills, Upload skill, wskaż pobrany plik (zwykle leży w folderze Pobrane; jeśli menu nazywa się inaczej, poproś o zrzut ekranu i prowadź według niego). Jeśli
aplikacja nie przyjmie pliku, bo skill o tej nazwie już jest: najpierw usuń stary w tym samym
miejscu, potem wgraj nowy. Jeden skill na raz, potwierdzasz każdy.

**Tryb AKTUALIZACJA, dodatkowo:** pobierz `CHANGELOG.md`. Dla wpisów nowszych niż `wersja_kitu`
pokaż najwyżej 5 jednym zdaniem każdy (co zyskuje człowiek). Pola `migracja` wykonaj w
`.kit/konfiguracja.json` za jedną zgodą na całość, potem ustaw `wersja_kitu` na wersję z repo.

**Gdzie jest „katalog tego skilla”.** Skille opisują skrypty jako `<katalog tego skilla>/kod/...`. Claude Code: `~/.claude/skills/<nazwa>`. ChatGPT na komputerze: `~/.agents/skills/<nazwa>`. Aplikacja albo Cowork: znajdź go poleceniem `find / -type d -path "*skills/<nazwa>/kod" 2>/dev/null | head -3` (w sandboxie Cowork szukaj od `/sessions` i `/mnt`). Nie znalazłeś w jednej próbie: zostań przy trybie podstawowym i powiedz to jednym zdaniem.

## Krok 3. Rozmowa startowa (tylko tryb NOWY)

Pobierz `onboarding-prompt.txt` z plików surowych i prowadź według niego w tej samej rozmowie.
Repo nie leży obok? Wszędzie, gdzie prompt mówi o plikach repo (`paczki/`, `konfiguracja/`,
`skille/`), bierzesz je z plików surowych. Instalację skilli z jego części „Na koniec” już
zrobiłeś w kroku 2: dograj tylko to, co rozmowa dodatkowo wybrała, tą samą drogą.

## Krok 4. Folder roboczy, zasady pracy i mapy

Pobierz `PRZESTRZEN.md` z plików surowych i prowadź według niego. Pomiń, jeśli plik zasad (`CLAUDE.md` albo `AGENTS.md`)
i `Mapa folderu.md` już są i człowiek nie chce zmian.

## Krok 5. Sprawdzenie i koniec

Nowe skille działają w **nowej** rozmowie. Daj człowiekowi dokładnie to:

1. „Otwórz nową rozmowę (w tym samym folderze) i napisz: `Ustalmy testowo: spotkanie zespołu
   jest we wtorki o 9:00.`”
2. „Na końcu odpowiedzi powinna być linijka `💾 Zapisać? ...`. Odpowiedz `tak`.”
3. „Nie ma tej linijki? Wróć tutaj i napisz «nie ma», naprawimy.”

Na koniec w czacie najwyżej 5 punktów: co zainstalowane, gdzie są zasady i mapy, jak dopisać
nową zasadę (edycja `CLAUDE.md` w Obsidianie albo zdanie „dopisz to do zasad pracy”), że kolejne
wersje sprawdza zdanie „sprawdź aktualizacje”, i że na `💾 Zapisać?` wystarczy odpowiadać „tak”.

## Czego nie robisz

- Nie edytujesz treści skilli. Dopasowanie idzie do `.kit/konfiguracja.json` i notatek.
- Nie kopiujesz przykładów z tego pliku ani z promptu startowego do vaultu jako danych.
- Nie każesz człowiekowi niczego instalować (Python, git, terminal). To zawsze opcja, nie wymóg.
- Nie zostawiasz go z błędem bez następnego kroku.
