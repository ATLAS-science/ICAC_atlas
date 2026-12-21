"""Write the programme files of the ACSOS (ICAC) atlas from dblp.

ICAC, the International Conference on Autonomic Computing, met every year from 2004 to 2019. In 2020 it was
joined with SASO (Self-Adaptive and Self-Organizing Systems) into ACSOS, the IEEE International Conference on
Autonomic Computing and Self-Organizing Systems. The atlas shows ICAC 2004-2019 and ACSOS 2020 and later as one
conference; SASO 2007-2019 was a conference of its own and is not in it.

The papers are not copied by hand: they come from dblp, which lists every paper with its authors and
gives every author a *dblp person id* ("pid"). Two people with the same name have different pids
(dblp prints them "Gang Li 0015", "Gang Li 0001"), so the pid tells people apart better than the name.

Input file (made once from the dblp XML dump https://dblp.org/xml/; it is not kept in this repository):
  dblp tsv   one line per dblp record, TAB-separated: year, dblp key, dblp type, title, authors, pages,
             doi, crossref (the dblp key of the book). Authors are "Name#pid" joined by ";".
             Records of the books conf/icac/ and conf/acsos/ (https://dblp.org/db/conf/icac/,
             https://dblp.org/db/conf/acsos/).
The conference itself is in the books conf/icac/<year>, conf/acsos/<year> and in the companion books
conf/acsos/<year>c. Some of these books also hold the workshops held with the conference; every workshop has
its own organizers and programme committee and is not counted here (SECTIONS, kind "out").

Run:  python3 tools/import_dblp.py --dblp dblp-icac-all.tsv
It writes data/programs/icac<year>.txt and the dblp ids of all people at the end of data/people.yaml
(after the line "# dblp ids, written by tools/import_dblp.py").

How a person is written in a programme file: "Gang Li {Gang Li Dblpgcxccffyfb}".
The page shows the name as dblp prints it, without the number ("Gang Li").
The part in braces is the person's id: the name plus the dblp pid written in letters
(digits 0-9 -> a-j, "/" -> x, "-" -> y). So every dblp person is exactly one circle.

Kinds: SECTIONS says what the pages of a book are, read from the programmes and the tables of contents:
keynotes and invited talks, tutorials (written as talks), posters and demos (written under "@session Posters"
and counted as posters). Everything else is a paper, also the short papers, the papers of the doctoral
symposium and the artifact papers of ACSOS.
"""
import argparse
import collections
import html
import pathlib
import re

from atlas_lib import DATA, PROGRAMS, config, name_key, title_key

MARK = "# dblp ids, written by tools/import_dblp.py (do not edit by hand below this line)"
CONF = config()["id"]
SUFFIX = re.compile(r"\s+\d{4}$")          # dblp homonym number: "Gang Li 0015"
BOOK = re.compile(r"^conf/(?:icac|acsos)/(\d{4})(c?)$")
# book -> (first page from, to, kind): kind = keynote, invited, talk, poster, paper or out (a workshop)
SECTIONS = {
    "2004": [(266, 341, "poster")],
    "2005": [(315, 325, "paper"), (300, 394, "poster")],
    "2006": [(1, 2, "keynote"), (279, 320, "poster")],
    "2008": [(195, 212, "poster")],
    "2009": [(1, 2, "keynote")],
    "2011": [(1, 2, "keynote"), (161, 194, "poster"), (195, 196, "keynote")],
    "2012": [(1, 2, "keynote"), (103, 104, "keynote"), (179, 180, "keynote")],
    "2015": [(133, 166, "poster"), (243, 348, "out")],
    "2016": [(1, 4, "keynote"), (219, 242, "poster"), (243, 387, "out")],
    "2017": [(69, 82, "poster"), (239, 292, "out"), (293, 294, "keynote")],
    "2020c": [(1, 223, "out"), (224, 233, "poster"), (249, 253, "talk")],
    "2021c": [(1, 274, "out"), (287, 288, "talk"), (289, 300, "poster"), (319, 321, "talk")],
    "2022c": [(49, 54, "talk"), (70, 75, "poster"), (76, 138, "out")],
    "2023c": [(27, 32, "poster"), (33, 34, "talk"), (35, 151, "out")],
    "2024c": [(1, 120, "out"), (121, 139, "talk"), (176, 183, "poster")],
    "2025c": [(69, 175, "out"), (197, 208, "poster"), (209, 214, "talk")],
    "2026c": [(38, 213, "out"), (214, 215, "talk"), (299, 302, "poster")],
}
TWO_PAGE_POSTERS = {2009, 2010}            # every other text of two pages in the book is a poster
# papers of a workshop whose page numbers start again at 1 in the companion book of 2025
OUT_TITLES = ("Intelligent Value-Co-Creation", "Self-Evaluation can Help")
FRONT = re.compile(r"^(foreword|preface|front matter|message from|welcome|in memoriam|organi[sz]ing committee|"
                   r"program(me)? committee|author index|copyright|title page|table of contents)", re.I)


def code(pid):
    out = []
    for c in pid.lower():
        if c.isdigit():
            out.append("abcdefghij"[int(c)])
        elif c.isalpha():
            out.append(c)
        elif c == "/":
            out.append("x")
        else:
            out.append("y")
    return "Dblp" + "".join(out)


def clean_title(t):
    t = html.unescape(t).strip().replace("|", "/")
    t = re.sub(r"<[^>]+>", "", t)
    if "$" in t:             # "$\\mathrm{C}^{2} \\text{FL}$" -> "C²FL"
        t = t.replace("^{2}", "²")
        t = re.sub(r"\\(?:mathrm|text)|[${}]|(?<=²) ", "", t)
    t = re.sub(r"\s+", " ", t)
    if t.endswith(".") and not t.endswith(".."):
        t = t[:-1]
    if t and t[:1] in "@#":
        t = "\u200b" + t     # a title may not start like a command or a comment
    return t


def pages_of(pages):
    """(first page, number of pages); pages may be "12-15", "127-" or "3"; for ACM article numbers
    ("49:1-49:5") the first "page" is the article number (49)."""
    p = (pages or "").strip()
    m = re.match(r"(\d+):(\d+)\s*-\s*\d+:(\d+)$", p)
    if m:
        return int(m.group(1)), int(m.group(3)) - int(m.group(2)) + 1
    m = re.match(r"(?:\d+:)?(\d+)\s*-\s*(?:\d+:)?(\d+)$", p)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return a, (b - a + 1 if b >= a else 99)
    m = re.match(r"(?:\d+:)?(\d+)", p)
    return (int(m.group(1)), 1 if re.fullmatch(r"\d+", p) else 99) if m else (10 ** 6, 99)


def read_tsv(path):
    return [l.split("\t") for l in pathlib.Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def kind_of(title, pages, book):
    first, n = pages_of(pages)
    if book == "2025c" and title.startswith(OUT_TITLES):
        return "out"
    for lo, hi, kind in SECTIONS.get(book, []):
        if lo <= first <= hi:
            return kind
    return "poster" if int(book[:4]) in TWO_PAGE_POSTERS and n <= 2 else "paper"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dblp", required=True)
    args = ap.parse_args()
    lines = []
    for f in read_tsv(args.dblp):
        f = f + [""] * (8 - len(f))
        m = BOOK.match(f[7])
        if not m:
            continue
        if kind_of(clean_title(f[3]), f[5], m.group(1) + m.group(2)) == "out":
            continue
        lines.append(f)
    # one id per dblp person, even when papers print the name in two ways: the most used spelling
    spellings = collections.defaultdict(collections.Counter)
    for f in lines:
        for a in html.unescape(f[4]).split(";"):
            if a:
                name, _, pid = a.rpartition("#")
                if pid:
                    spellings[pid][SUFFIX.sub("", name).strip()] += 1
    main_name = {pid: sorted(c.items(), key=lambda x: (-x[1], x[0]))[0][0] for pid, c in spellings.items()}
    pid_of = {}

    def person(a):
        name, _, pid = a.rpartition("#")
        shown = SUFFIX.sub("", name).strip()
        if not pid:
            return shown
        full = f"{main_name[pid]} {code(pid)}"
        pid_of[name_key(full)] = pid
        return f"{shown} {{{full}}}"

    by_year = collections.defaultdict(list)
    for f in lines:
        by_year[int(BOOK.match(f[7]).group(1))].append(f)
    for year in sorted(by_year):
        recs = by_year[year]
        books = sorted({f[7] for f in recs})
        name = f"ICAC {year}" if year < 2020 else f"ACSOS {year}"
        head = [f"# {name}",
                "# source: https://dblp.org/ (" + ", ".join(books) + ")",
                "#   (dblp XML dump https://dblp.org/xml/ of 2026-12-03, read 2026-12-21)",
                "# checked 2026-12-21 against OpenAlex (the records of the IEEE and ACM proceedings;"
                " 2013 and 2014 against the programme of USENIX): dblp lists every paper.",
                "# All papers of the proceedings, in the order of their first pages."]
        if any(k == "out" for b in books for *_, k in SECTIONS.get(b.split("/")[-1], [])):
            head.append("# The book also holds the workshops held with the conference; they are left out here.")
        head.append("# GAP: no sessions or session chairs (the proceedings list the papers only).")
        body, left, seen, posters = [], [], set(), []
        for f in sorted(recs, key=lambda f: (f[7].endswith("c"), pages_of(f[5])[0], f[1])):
            key, typ, title, authors, pages = f[1], f[2], f[3], f[4], f[5]
            title = clean_title(title)
            if typ == "Editorship":
                continue
            people = [person(a) for a in html.unescape(authors).split(";") if a]
            if FRONT.search(title):
                left.append(f"# front matter, not a paper: {title}")
                continue
            if not people:
                left.append(f"# no authors, left out: {title}")
                continue
            tk = title_key(title)
            if tk in seen:
                left.append(f"# listed twice, kept once: {title}")
                continue
            seen.add(tk)
            kind = kind_of(title, pages, f[7].split("/")[-1])
            line = f"{'' if kind in ('paper', 'poster') else '@' + kind + ' '}{title} | {'; '.join(people)}"
            (posters if kind == "poster" else body).append(line)
        if posters:
            body += ["@session Posters |"] + posters
        (PROGRAMS / f"{CONF}{year}.txt").write_text("\n".join(head + left + body) + "\n", encoding="utf-8")
        print(f"{CONF}{year}.txt: {len(body) - (1 if posters else 0)} items ({len(posters)} posters), {len(left)} left out")
    # dblp ids of every person in every programme file
    path = DATA / "people.yaml"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    head = text.split(MARK)[0].rstrip() + "\n\n"
    old = {}
    for m in re.finditer(r"- \{id: (name:[a-z0-9-]+), dblp: \"([^\"]+)\"\}", text.split(MARK)[1] if MARK in text else ""):
        old[m.group(1)] = m.group(2)
    old.update(pid_of)
    used = set()
    for p in PROGRAMS.glob(f"{CONF}*.txt"):
        for m in re.finditer(r"\{([^}]+)\}", p.read_text(encoding="utf-8")):
            used.add(name_key(m.group(1)))
    body = [f"  - {{id: {k}, dblp: \"{old[k]}\"}}" for k in sorted(used) if k in old]
    if "info:" not in head:
        head += "info:\n"
    path.write_text(head + MARK + "\n" + "\n".join(body) + "\n", encoding="utf-8")
    print(f"people.yaml: {len(body)} dblp ids")


if __name__ == "__main__":
    main()
