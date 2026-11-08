#!/usr/bin/env python3
"""
vault_lint.py: higiena vaultu Obsidian (zero-token, bez modeli AI).

Sprawdza spójność wewnętrzną vaulta: pliki .md i wikilinki [[...]] między nimi.
Cztery klasy znalezisk:
  1. Martwe linki   : wikilink wskazuje na notatkę .md, która nie istnieje.
  2. Sieroty        : notatka .md, do której nie prowadzi żaden wikilink z reszty vaulta
                       (poza naturalnymi wyjątkami: Dziennik/, _inbox/, Archiwum/).
  3. Nieaktualne    : najnowsza data zapisana W NOTATCE (frontmatter data:/aktualizacja:,
                      linia **Data:**, nagłówek z datą RRRR-MM-DD) starsza niż 90 dni.
                      mtime tylko awaryjnie, gdy notatka nie ma żadnej daty: synchronizacja
                      chmury potrafi nadpisać mtime całego vaultu. Dziennik, inbox, archiwum
                      i notatki wejściowe (mapy, indeksy) są pomijane.
  4. Szkice         : notatka zawiera marker TODO/SZKIC/"do uzupełnienia" na starcie treści
                       lub w tytule.
  6. Pojęcia bez strony: martwy link powtarzający się w co najmniej 2 notatkach, czyli temat,
                       który wraca i zasługuje na własną stronę (strona do założenia).
  5. Sprzeczności   : ta sama "znana wartość" (np. budżet HOT.md w znakach) opisana różnymi
                       liczbami w różnych notatkach. Lista sprawdzanych faktów jest w
                       FACT_PATTERNS niżej, celowo krótka, dopisuj kolejne wzorce w miarę
                       potrzeby, to nie jest uniwersalny wykrywacz sprzeczności (na to trzeba
                       by modelu, nie regexu), tylko strażnik dla konkretnych, powtarzających
                       się liczb, które już raz się rozjechały.
Dodatkowo: stan Inboxu (ile plików .md leży bezpośrednio w _inbox/, jeśli folder istnieje).

Tryb domyślny: tylko raport na stdout. NIC nie zapisuje.

Tryb --fix-safe (domyślnie dry-run): dla każdego martwego linku szuka DOKŁADNIE JEDNEGO
kandydata, notatki, której znormalizowana nazwa zgadza się z celem linku, i pokazuje
podgląd naprawy (stary cel → nowy cel). Nic nie zmienia bez --apply.

Tryb --fix-safe --apply: rzeczywiście podmienia bezpieczne linki w plikach źródłowych
(zachowując alias |... i nagłówek #... z oryginału), po zrobieniu backupu KAŻDEGO
modyfikowanego pliku do <vault>/.vault-lint-backup/<RRRR-MM-DD>/<względna ścieżka>.
Nie usuwa plików, nie scala notatek, nie dopisuje nowych linków, nie zgaduje po treści.

Użycie:
    python3 vault_lint.py --vault "/ścieżka/do/vaultu"
    python3 vault_lint.py --vault "/ścieżka/do/vaultu" --max 20
    python3 vault_lint.py --vault "/ścieżka/do/vaultu" --fix-safe
    python3 vault_lint.py --vault "/ścieżka/do/vaultu" --fix-safe --apply
    python3 vault_lint.py --vault "/ścieżka/do/vaultu" --today 2026-10-10 --stale-days 60

Dopasowanie do osoby w <vault>/.kit/konfiguracja.json, klucz `lint`:
  `dni_nieaktualne` (domyślnie 90), `foldery_bez_sierot` (dopisywane do domyślnych),
  `fakty`: lista {"etykieta": ..., "wzorzec": regex z jedną grupą liczby}, dopisywana
  do FACT_PATTERNS. Tak dodajesz własne liczby, które nie mogą się rozjechać.

Kod wyjścia: 0 = czysto (brak znalezisk), 1 = są znaleziska, 2 = błąd (np. brak vaulta).
"""

import argparse
import datetime
import os
import re
import shutil
import sys
import unicodedata

BACKUP_DIR_NAME = ".vault-lint-backup"
STALE_DAYS = 90
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
DATE_RE = re.compile(r"(20\d\d-\d\d-\d\d)")
# Linie, w których data oznacza "stan na dzień", a nie przypadkową wzmiankę w treści.
DECLARED_DATE_LINE_RE = re.compile(
    r"^(?:data|aktualizacja|updated|zaktualizowano)\s*:|^\*\*data:\*\*|^#{1,6}\s.*20\d\d-\d\d-\d\d",
    re.IGNORECASE)
WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(#[^\]|]*)?(\|[^\]]*)?\]\]")
DRAFT_MARKERS = ("todo", "do uzupełnienia", "szkic", "[szkic]")
EXEMPT_ORPHAN_DIRS = ("dziennik", "_inbox", "archiwum")
FENCE_RE = re.compile(r"^\s*```")
# Placeholdery używane w dokumentacji/instrukcjach jako przykład składni linku, nie prawdziwe cele.
PLACEHOLDER_TARGETS = {
    "nazwa notatki", "tytuł notatki", "cel", "link", "embed", "alias", "nagłówek",
    "przykład", "rrrr-mm-dd", "...", "notatka", "nazwa", "temat",
}

# Znane fakty, których wartość liczbowa powinna być spójna w całym vaulcie.
# Każdy wzorzec musi mieć DOKŁADNIE jedną grupę przechwytującą (liczbę).
# Znalezisko z 2026-08-22: budżet HOT.md opisany jako 4000 w SKILL.md skilla `zapisz`
# i jako 4500 w skillu `hot-slim` oraz w pamięci sesji, realna sprzeczność, niewykrywalna
# starymi czterema klasami, bo obie wartości są "poprawnym" tekstem, tylko się nie zgadzają.
FACT_PATTERNS = [
    # Łapie "budżet 4500 znaków", "budżetu (domyślnie 4500 znaków)", "budżet całości 4 500 znaków",
    # ale NIE pomiary typu "przekroczenie budżetu o 906 znaków" (fałszywe sprzeczności).
    ("budżet HOT.md (znaki)", re.compile(
        r"bud[żz]et(?:u)?\b(?!\s+o\s)[^\d<>\n]{0,25}?(\d[\d\s]{2,5})\s*znak", re.IGNORECASE)),
]


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_konfig


def zastosuj_konfiguracje(vault):
    """Dokłada ustawienia osoby z .kit/konfiguracja.json do wartości domyślnych."""
    global STALE_DAYS, EXEMPT_ORPHAN_DIRS
    konf = kit_konfig.wczytaj(vault)
    STALE_DAYS = int(kit_konfig.wartosc(konf, "lint.dni_nieaktualne", STALE_DAYS))
    dodatkowe = [d.lower() for d in (kit_konfig.wartosc(konf, "lint.foldery_bez_sierot", []) or [])]
    EXEMPT_ORPHAN_DIRS = tuple(EXEMPT_ORPHAN_DIRS) + tuple(dodatkowe)
    for fakt in kit_konfig.wartosc(konf, "lint.fakty", []) or []:
        try:
            FACT_PATTERNS.append((fakt["etykieta"], re.compile(fakt["wzorzec"], re.IGNORECASE)))
        except (KeyError, re.error) as e:
            print(f"UWAGA: pomijam fakt z konfiguracji {fakt!r}: {e}")


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def norm_name(s: str) -> str:
    """Znormalizowana nazwa do porównań: NFC, lowercase, przycięte spacje."""
    return nfc(s).strip().lower()


def iter_md_files(vault: str):
    """Zwraca listę (ścieżka_bezwzględna, ścieżka_względna) dla wszystkich .md,
    pomijając katalog backupu."""
    result = []
    for root, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if d != BACKUP_DIR_NAME and not d.startswith(".") and d != "_kwarantanna"]
        rel_root = os.path.relpath(root, vault)
        if rel_root != "." and (rel_root == BACKUP_DIR_NAME or rel_root.startswith(BACKUP_DIR_NAME + os.sep)):
            continue
        for f in files:
            if f.lower().endswith(".md"):
                abspath = os.path.join(root, f)
                relpath = os.path.relpath(abspath, vault)
                result.append((abspath, relpath))
    return result


def read_text(path: str):
    """Czyta plik jako tekst, ignorując błędy dekodowania. Zwraca None jeśli nie da się."""
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def extract_links(content: str):
    """Zwraca listę (cel_surowy, nagłówek, alias, pozycja_linii) z treści.
    Pomija linki wewnątrz bloków kodu (```...```) i linki owinięte w inline code
    (`` `[[...]]` ``), to zwykle przykłady składni w dokumentacji, nie prawdziwe cele."""
    links = []
    in_fence = False
    for i, line in enumerate(content.split("\n"), 1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        # Wszystko w `...` to kod albo przykład, nie link. Maskujemy spacjami, żeby kolumny
        # się nie przesuwały.
        line = INLINE_CODE_RE.sub(lambda mm: " " * len(mm.group(0)), line)
        for m in WIKILINK_RE.finditer(line):
            target, heading, alias = m.group(1), m.group(2) or "", m.group(3) or ""
            # [[cel\|alias]] w tabeli: backslash ucieka przed pipe, nie należy do celu
            target = target.strip().rstrip("\\").strip()
            if norm_name(target) in PLACEHOLDER_TARGETS:
                continue
            links.append((target, heading, alias, i))
    return links


def build_name_index(md_files):
    """Mapa: znormalizowana nazwa pliku (bez .md) -> lista relpath (dla wykrywania
    duplikatów nazw w różnych folderach)."""
    idx = {}
    for abspath, relpath in md_files:
        base = os.path.basename(relpath)
        stem = base[:-3] if base.lower().endswith(".md") else base
        key = norm_name(stem)
        idx.setdefault(key, []).append(relpath)
    return idx


def target_stem(target: str) -> str:
    """Cel linku Obsidian rozwiązywany po samej nazwie pliku, niezależnie od folderu.
    Odetnij ewentualny prefiks folderu (Obsidian i tak dopasowuje po basename)."""
    t = target.strip()
    if "/" in t:
        t = t.rsplit("/", 1)[-1]
    if t.lower().endswith(".md"):
        t = t[:-3]
    return t


def is_non_md_target(target: str) -> bool:
    """True jeśli link wskazuje na plik z rozszerzeniem inne niż .md (np. .py, .png)."""
    t = target.strip()
    base = t.rsplit("/", 1)[-1] if "/" in t else t
    if "." not in base:
        return False
    ext = base.rsplit(".", 1)[-1].lower()
    return ext not in ("",) and ext != "md" and 1 <= len(ext) <= 5 and ext.isalnum()


def is_exempt_orphan(relpath: str) -> bool:
    parts = [nfc(p).lower() for p in relpath.split(os.sep)]
    if any(p in EXEMPT_ORPHAN_DIRS for p in parts[:-1]):
        return True
    # Notatki wejściowe: na nie z definicji nikt nie linkuje, bo to one linkują do reszty.
    b = parts[-1]
    return (b.startswith("00 ") or b.startswith("0.0 ") or "(indeks)" in b or "mapa" in b
            or b in ("hot.md", "claude.md", "readme.md", "index.md", "przestrzen.md"))


def declared_date(content: str):
    """Najnowsza data "stanu na dzień" zapisana w notatce, albo None."""
    best = None
    for line in content.split("\n"):
        ls = line.strip()
        if not DECLARED_DATE_LINE_RE.match(ls):
            continue
        for d in DATE_RE.findall(ls):
            try:
                dd = datetime.date.fromisoformat(d)
            except ValueError:
                continue
            if best is None or dd > best:
                best = dd
    return best


def find_contradictions(file_contents: dict):
    """Dla każdego wzorca w FACT_PATTERNS: zbiera (relpath, wartość, fragment) ze wszystkich
    plików, i jeśli padło więcej niż jedna odrębna wartość (po usunięciu spacji z liczby),
    zwraca to jako sprzeczność. Zwraca listę (etykieta, [(relpath, wartość, fragment), ...])."""
    results = []
    for label, pattern in FACT_PATTERNS:
        hits = []
        for relpath, content in file_contents.items():
            czesci = [nfc(c).lower() for c in relpath.split(os.sep)]
            if any(c in EXEMPT_ORPHAN_DIRS for c in czesci[:-1]) or "log" in czesci[-1]:
                continue  # dziennik, archiwum, logi cytują stan z przeszłości, to nie sprzeczność
            for m in pattern.finditer(content):
                value = re.sub(r"\s+", "", m.group(1))
                start = max(0, m.start() - 20)
                end = min(len(content), m.end() + 10)
                fragment = content[start:end].replace("\n", " ").strip()
                hits.append((relpath, value, fragment))
        distinct_values = {v for _, v, _ in hits}
        if len(distinct_values) > 1:
            results.append((label, hits))
    return results


def find_draft_marker(content: str, title: str):
    head = content[:500].lower()
    title_l = title.lower()
    for marker in DRAFT_MARKERS:
        if marker in head or marker in title_l:
            return marker
    return None


def do_report(vault: str, max_examples: int, fix_safe: bool, apply_fix: bool,
              today: datetime.date = None, stale_days: int = None):
    md_files = iter_md_files(vault)
    if not md_files:
        print(f"BŁĄD: brak plików .md w vaulcie {vault}")
        return 2

    name_index = build_name_index(md_files)  # klucz -> [relpath,...]
    all_stems = set(name_index.keys())

    today = today or datetime.date.today()
    stale_days = STALE_DAYS if stale_days is None else stale_days
    linked_targets = set()  # znormalizowane stemy, do których prowadzi jakiś link

    dead_links = []       # (src_relpath, linia, cel_surowy)
    fix_candidates = []   # (src_relpath, linia, cel_surowy, nagłówek, alias, nowy_cel_relpath)

    file_contents = {}

    for abspath, relpath in md_files:
        content = read_text(abspath)
        if content is None:
            print(f"UWAGA: pomijam nieczytelny plik: {relpath}")
            continue
        file_contents[relpath] = content
        links = extract_links(content)
        for target, heading, alias, lineno in links:
            if is_non_md_target(target):
                continue
            stem = target_stem(target)
            key = norm_name(stem)
            linked_targets.add(key)
            if key not in all_stems:
                dead_links.append((relpath, lineno, target))
                # kandydat do fix-safe: dokładnie jedno globalnie unikatowe dopasowanie
                candidates = name_index.get(key, [])
                if len(candidates) == 1:
                    fix_candidates.append((relpath, lineno, target, heading, alias, candidates[0]))

    # Sieroty
    orphans = []
    orphans_exempt = []
    for abspath, relpath in md_files:
        base = os.path.basename(relpath)
        stem = base[:-3] if base.lower().endswith(".md") else base
        key = norm_name(stem)
        if key not in linked_targets:
            if is_exempt_orphan(relpath):
                orphans_exempt.append(relpath)
            else:
                orphans.append(relpath)

    # Nieaktualne
    stale = []
    stale_from_mtime = 0
    for abspath, relpath in md_files:
        if is_exempt_orphan(relpath):
            continue  # dziennik, archiwum, indeksy: wiek to ich natura, nie dług
        d = declared_date(file_contents.get(relpath) or "")
        source = "data w notatce"
        if d is None:
            try:
                d = datetime.date.fromtimestamp(os.path.getmtime(abspath))
            except OSError:
                continue
            source = "mtime"
        age_days = (today - d).days
        if age_days > stale_days:
            stale.append((relpath, age_days, source))
            if source == "mtime":
                stale_from_mtime += 1

    # Szkice
    drafts = []
    for abspath, relpath in md_files:
        content = file_contents.get(relpath)
        if content is None:
            continue
        title = os.path.basename(relpath)[:-3]
        marker = find_draft_marker(content, title)
        if marker:
            drafts.append((relpath, marker))

    # Sprzeczności liczbowe
    contradictions = find_contradictions(file_contents)

    # Inbox
    inbox_dir = os.path.join(vault, "_inbox")
    inbox_count = None
    if os.path.isdir(inbox_dir):
        inbox_count = sum(
            1 for f in os.listdir(inbox_dir)
            if f.lower().endswith(".md") and os.path.isfile(os.path.join(inbox_dir, f))
        )

    # ---- Raport ----
    print(f"Vault: {vault}")
    print(f"Notatek .md: {len(md_files)}\n")

    print(f"=== 1. Martwe linki: {len(dead_links)} ===")
    for relpath, lineno, target in dead_links[:max_examples]:
        print(f"  {relpath}:{lineno} -> [[{target}]]")
    if len(dead_links) > max_examples:
        print(f"  ... i {len(dead_links) - max_examples} więcej")
    print()

    print(f"=== 2. Sieroty: {len(orphans)} (+ {len(orphans_exempt)} wyjątków: Dziennik/_inbox/Archiwum) ===")
    for relpath in orphans[:max_examples]:
        print(f"  {relpath}")
    if len(orphans) > max_examples:
        print(f"  ... i {len(orphans) - max_examples} więcej")
    print()

    print(f"=== 3. Nieaktualne (>{stale_days} dni od daty w notatce, dzień odniesienia {today}): "
          f"{len(stale)} (w tym z mtime, bo brak daty: {stale_from_mtime}) ===")
    for relpath, age_days, source in sorted(stale, key=lambda x: -x[1])[:max_examples]:
        print(f"  {relpath} ({age_days} dni, {source})")
    if len(stale) > max_examples:
        print(f"  ... i {len(stale) - max_examples} więcej")
    print()

    print(f"=== 4. Szkice / do uzupełnienia: {len(drafts)} ===")
    for relpath, marker in drafts[:max_examples]:
        print(f"  {relpath} (marker: {marker})")
    if len(drafts) > max_examples:
        print(f"  ... i {len(drafts) - max_examples} więcej")
    print()

    print(f"=== 5. Sprzeczności liczbowe: {len(contradictions)} ===")
    for label, hits in contradictions:
        wartosci = sorted({v for _, v, _ in hits})
        print(f"  {label}: znalezione wartości {wartosci}")
        for relpath, value, fragment in hits[:max_examples]:
            print(f"    {relpath} = {value}  (…{fragment}…)")
    if not contradictions:
        print("  (brak, ale sprawdzanych wzorców jest tylko kilka, patrz FACT_PATTERNS)")
    print()

    # 6. Pojęcia bez własnej strony: ten sam martwy link
    # w co najmniej dwóch różnych notatkach to nie literówka, tylko temat, który wraca
    # i nie ma jeszcze strony. To propozycja nowej notatki, nie błąd do naprawy.
    zrodla_celu = {}
    for relpath, _, target in dead_links:
        zrodla_celu.setdefault(norm_name(target_stem(target)), (target, set()))[1].add(relpath)
    kandydaci = sorted(((t, z) for t, z in zrodla_celu.values() if len(z) >= 2), key=lambda x: -len(x[1]))
    print(f"=== 6. Pojęcia bez własnej strony (martwy link w 2+ notatkach): {len(kandydaci)} ===")
    for target, zrodla in kandydaci[:max_examples]:
        print(f"  [[{target}]] wspomniane w {len(zrodla)} notatkach: {', '.join(sorted(zrodla)[:3])}")
    if not kandydaci:
        print("  (brak)")
    print()

    if inbox_count is not None:
        print(f"=== Stan Inboxu: {inbox_count} plików .md bezpośrednio w _inbox/ ===\n")
    else:
        print("=== Stan Inboxu: folder _inbox/ nie istnieje w tym vaulcie ===\n")

    exit_code = 1 if (dead_links or orphans or stale or drafts or contradictions) else 0

    if fix_safe:
        print(f"=== --fix-safe: bezpieczni kandydaci do naprawy: {len(fix_candidates)} ===")
        for src, lineno, old_target, heading, alias, new_relpath in fix_candidates[:max_examples]:
            new_stem = os.path.basename(new_relpath)
            if new_stem.lower().endswith(".md"):
                new_stem = new_stem[:-3]
            print(f"  {src}:{lineno}  [[{old_target}{heading}{alias}]]  ->  cel: {new_stem}")
        if len(fix_candidates) > max_examples:
            print(f"  ... i {len(fix_candidates) - max_examples} więcej")

        no_candidates = len(dead_links) - len(fix_candidates)
        print(f"  (pozostałe {no_candidates} martwych linków: 0 lub >1 kandydatów, zostawiam)")
        print()

        if apply_fix and fix_candidates:
            today = datetime.date.today().isoformat()
            backup_root = os.path.join(vault, BACKUP_DIR_NAME, today)
            # grupuj po pliku źródłowym
            by_file = {}
            for src, lineno, old_target, heading, alias, new_relpath in fix_candidates:
                by_file.setdefault(src, []).append((lineno, old_target, heading, alias, new_relpath))

            changed_files = 0
            changed_links = 0
            for relpath, items in by_file.items():
                abspath = os.path.join(vault, relpath)
                content = file_contents.get(relpath)
                if content is None:
                    continue
                # backup przed modyfikacją
                backup_path = os.path.join(backup_root, relpath)
                os.makedirs(os.path.dirname(backup_path), exist_ok=True)
                shutil.copy2(abspath, backup_path)

                new_content = content
                for lineno, old_target, heading, alias, new_relpath in items:
                    new_stem = os.path.basename(new_relpath)
                    if new_stem.lower().endswith(".md"):
                        new_stem = new_stem[:-3]
                    old_link = f"[[{old_target}{heading}{alias}]]"
                    new_link = f"[[{new_stem}{heading}{alias}]]"
                    if old_link in new_content:
                        new_content = new_content.replace(old_link, new_link)
                        changed_links += 1

                if new_content != content:
                    with open(abspath, "w", encoding="utf-8") as f:
                        f.write(new_content)
                    changed_files += 1

            print(f"ZASTOSOWANO: {changed_links} linków naprawionych w {changed_files} plikach.")
            print(f"Backup oryginałów: {backup_root}")
        elif apply_fix:
            print("Brak bezpiecznych kandydatów, nic do zastosowania.")
        else:
            print("(To był tylko podgląd. Użyj --fix-safe --apply, żeby faktycznie naprawić.)")
        print()

    if exit_code == 0:
        print("Vault czysty. Nic do zrobienia.")
    else:
        print("=== RAPORT: są znaleziska (patrz sekcje wyżej) ===")

    return exit_code


def main():
    parser = argparse.ArgumentParser(
        description="Higiena vaultu Obsidian: martwe linki, sieroty, nieaktualne, szkice, sprzeczności liczbowe, stan inboxu."
    )
    parser.add_argument("--vault", default=None, help="Ścieżka do korzenia vaultu (domyślnie autodetekcja)")
    parser.add_argument("--max", type=int, default=40, help="Limit przykładów na kategorię w raporcie (domyślnie 40)")
    parser.add_argument("--fix-safe", action="store_true", help="Pokaż/napraw bezpieczne kandydaty do naprawy martwych linków")
    parser.add_argument("--apply", action="store_true", help="Razem z --fix-safe: rzeczywiście zapisz naprawy (z backupem)")
    parser.add_argument("--today", default=None, help="Dzień odniesienia RRRR-MM-DD (domyślnie dziś)")
    parser.add_argument("--stale-days", type=int, default=None,
                        help="Próg nieaktualności w dniach (domyślnie z konfiguracji albo 90)")
    args = parser.parse_args()

    args.vault = kit_konfig.znajdz_vault(args.vault) or ""
    if not os.path.isdir(args.vault):
        print(f"BŁĄD: nie znaleziono vaulta pod {args.vault}")
        sys.exit(2)

    if args.apply and not args.fix_safe:
        print("BŁĄD: --apply wymaga --fix-safe")
        sys.exit(2)

    zastosuj_konfiguracje(args.vault)
    today = datetime.date.fromisoformat(args.today) if args.today else None
    code = do_report(args.vault, args.max, args.fix_safe, args.apply, today, args.stale_days)
    sys.exit(code)


if __name__ == "__main__":
    main()
