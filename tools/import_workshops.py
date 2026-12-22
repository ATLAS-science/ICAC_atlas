"""Write the data of the workshops held together with ICAC / ACSOS, one small atlas per workshop.

A workshop with its own organizers and its own programme committee is a meeting of its own, so it gets a
galaxy of its own in the joint atlas (and a page of its own here). A workshop that was held only together
with this conference has no repository of its own: it lives in a folder of this repository, for example
bads/ for BADS, with its data in bads/data/ and its page in docs/bads/ (build: ATLAS_SUB=bads). Its
editions say `host: icac`, so in the joint atlas its galaxy lies inside the ACSOS (ICAC) galaxy.

Not made here: workshops that also met with other conferences (VTDC, SISSY, eCAS, AMGCC, SOCO, DSS, SOAR,
SelfMan, MUCS, Feedback Computing). They have repositories of their own.

Where the papers come from:
- dblp (the same file as for tools/import_dblp.py): the workshop books of 2009-2011 (conf/icac/2009bads ...),
  ESOS 2013 (conf/usenix/2013esos), and the books that hold the conference and its workshops together. These
  are split by their pages (BOOKS below), read in the tables of contents of the books in IEEE Xplore and on
  the programme pages of the conference (2026-12-21);
- data/sources/workshop-papers.tsv: papers of workshop books that dblp does not have (ACM books of 2009-2012,
  from OpenAlex, https://openalex.org/) and keynotes from the programmes.

Run:  python3 tools/import_workshops.py --dblp dblp-icac-all.tsv --dblp <more files of the same form>
(TAB-separated: year, key, type, title, "Name#pid;...", pages, doi, book key; not kept in this repository).
It writes, for every workshop, <id>/data/atlas.yaml, workshops.yaml, programs/<id><year>.txt and the dblp
ids of its people at the end of <id>/data/people.yaml.
"""
import argparse
import collections
import html
import pathlib
import re

import yaml

from import_dblp import FRONT, SUFFIX, clean_title, code, pages_of, read_tsv

REPO = pathlib.Path(__file__).resolve().parent.parent
MARK = "# dblp ids, written by tools/import_workshops.py (do not edit by hand below this line)"
CONTACT = "ZGFuaWxhLmdvcm9kZWNreUBnbWFpbC5jb20="

# (book, first page, last page) -> (workshop id, year)
BOOKS = {
    ("conf/icac/2009bads", 0, 10**9): ("bads", 2009),
    ("conf/icac/2010bads", 0, 10**9): ("bads", 2010),
    ("conf/icac/2011bads", 0, 10**9): ("bads", 2011),
    ("conf/icac/2009acdc", 0, 10**9): ("acdc", 2009),
    ("conf/icac/2011oc", 0, 10**9): ("oc", 2011),
    ("conf/usenix/2013esos", 0, 10**9): ("esos", 2013),
    ("conf/icac/2015", 289, 324): ("selfiot", 2015),
    ("conf/icac/2015", 325, 348): ("das", 2015),
    ("conf/icac/2016", 243, 274): ("das", 2016),
    ("conf/icac/2016", 342, 362): ("sosemc", 2016),
    ("conf/icac/2016", 363, 387): ("mrt", 2016),
    ("conf/icac/2017", 233, 254): ("mrt", 2017),
    ("conf/icac/2017", 255, 278): ("seac", 2017),
    ("conf/icac/2017", 279, 292): ("sosemc", 2017),
    ("conf/saso/2019fasw", 116, 129): ("emsac", 2019),
    ("conf/saso/2019fasw", 130, 145): ("seac", 2019),
    ("conf/saso/2019fasw", 146, 163): ("sps", 2019),
    ("conf/acsos/2020c", 147, 193): ("seac", 2020),
    ("conf/acsos/2020c", 194, 223): ("sps", 2020),
    ("conf/acsos/2021c", 111, 149): ("seac", 2021),
    ("conf/acsos/2021c", 249, 274): ("sps", 2021),
    ("conf/acsos/2022c", 128, 138): ("sps", 2022),
    ("conf/acsos/2023c", 80, 103): ("sasso", 2023),
    ("conf/acsos/2023c", 110, 127): ("ai4as", 2023),
    ("conf/acsos/2023c", 128, 151): ("asmecc", 2023),
    ("conf/acsos/2024c", 47, 78): ("sasso", 2024),
    ("conf/acsos/2024c", 79, 120): ("ai4as", 2024),
    ("conf/acsos/2025c", 134, 147): ("sasso", 2025),
    ("conf/acsos/2025c", 148, 165): ("ai4as", 2025),
    ("conf/acsos/2025c", 166, 175): ("dat", 2025),
    ("conf/acsos/2026c", 134, 159): ("sasso", 2026),
    ("conf/acsos/2026c", 160, 195): ("ai4as", 2026),
    ("conf/acsos/2026c", 196, 213): ("aicracs", 2026),
}
# short invited texts in the workshop books: start of the title -> kind
TALKS = {"evolutionary computation: challenges": "@invited ", "methods for self-organizing distributed": "@invited ",
         "morphogenetic self-organization": "@keynote "}
# Editions whose papers are not found yet (known from the programmes of the conference)
LISTED = {"selfiot": {2013}, "mbds": {2013}, "seac": {2018}}

S = {}


def series(wid, short, name, intro, first=None, days=None, note=None):
    """first = the number of the first edition here (None: numbers not printed); days = the workshop's own day."""
    S[wid] = {"short": short, "name": name, "intro": intro, "first": first or {}, "days": days or {}, "note": note}


series("bads", "BADS", "Workshop on Bio-Inspired Algorithms for Distributed Systems",
       "a workshop on algorithms that copy nature (ants, evolution, swarms) to run large distributed computer systems",
       {2009: 1, 2010: 2, 2011: 3}, {2009: "June 19, 2009", 2010: "June 11, 2010", 2011: "June 14, 2011"})
series("acdc", "ACDC", "Workshop on Automated Control for Datacenters and Clouds",
       "a one-time workshop on data centres and clouds that control themselves", {2009: 1}, {2009: "June 19, 2009"})
series("gmac", "GMAC", "Workshop on Grids Meets Autonomic Computing",
       "a workshop on self-managing computing grids (many computers of many owners joined into one)",
       {2009: 1, 2010: 2})
series("oc", "OC", "Workshop on Organic Computing",
       "a one-time workshop on organic computing: technical systems that organize themselves like living beings",
       None, {2011: "June 18, 2011"})
series("ace", "ACE", "Workshop on Autonomic Computing in Economics",
       "a one-time workshop on using economic ideas (prices, markets) to control computer systems", {2011: 1})
series("ieemc", "IEEMC", "Workshop on E-Energy Market Challenge",
       "a one-time workshop on electricity markets run by software agents")
series("selfiot", "Self-IoT", "International Workshop on Self-Aware Internet of Things",
       "a workshop on the internet of things (many small connected devices) that watches and repairs itself",
       {2012: 1, 2013: 2, 2015: 3})
series("mbds", "MBDS", "Workshop on Management of Big Data Systems",
       "a workshop on running the computer systems that store and process very large data", {2012: 1, 2013: 2})
series("fedclouds", "FederatedClouds", "Workshop on Cloud Services, Federation, and the 8th Open Cirrus Summit",
       "a one-time workshop on joining the clouds of several owners")
series("esos", "ESOS", "Workshop on Embedded Self-Organizing Systems",
       "a one-time workshop on small built-in computers that organize themselves", None, {2013: "June 25, 2013"})
series("das", "DAS", "Workshop on Distributed Adaptive Systems",
       "a workshop on distributed systems that adapt to changes around them", {2015: 1, 2016: 2})
series("sosemc", "SOSeMC", "Workshop on Self-Organizing Self-Managing Clouds",
       "a workshop on clouds that organize and manage themselves", {2016: 1, 2017: 2})
series("mrt", "MRT-ICAC", "International Workshop on Models@run.time for Self-Aware Computing Systems",
       "a workshop on systems that keep a model of themselves while they run and use it to decide what to change",
       {2016: 1, 2017: 2}, None, "In 2018 it was joined with the workshop on Self-Aware Computing (SeAC).")
series("seac", "SeAC (MRT-SeAC)", "Workshop on Self-Aware Computing",
       "a workshop on computer systems that know their own state and goals; in 2018 it was held jointly with "
       "Models@run.time for Self-Aware Computing Systems, as MRT-SeAC")
series("emsac", "EMSAC", "Workshop on Evaluations and Measurements in Self-Aware Computing Systems",
       "a one-time workshop on measuring how well self-aware computer systems work", {2019: 1})
series("sps", "SPS", "International Workshop on Self-Protecting Systems",
       "a workshop on computer systems that protect themselves against attacks", {2019: 1})
series("sasso", "SaSSO", "International Workshop on Sustainable and Scalable Self-Organisation",
       "a workshop on self-organisation that saves resources and still works when the system grows",
       {2023: 1, 2024: 2, 2025: 3, 2026: 4})
series("ai4as", "AI4AS", "International Workshop on Artificial Intelligence for Autonomous Computing Systems",
       "a workshop on using artificial intelligence in computer systems that run themselves",
       {2023: 1, 2024: 2, 2025: 3, 2026: 4})
series("asmecc", "ASMECC", "Workshop on Autonomic and Self-* Management for the Edge-Cloud Continuum",
       "a one-time workshop on managing small computers near the user and large clouds as one system", {2023: 1})
series("dat", "DAT", "International Workshop on Digital Twin-enabled Autonomous Systems and Agents",
       "a one-time workshop on digital twins: exact computer copies of real things, used to control them", {2025: 1})
series("aicracs", "AICR-ACS", "International Workshop on AI-Driven Cyber-Resilience for Autonomous Cyber-Physical Systems",
       "a workshop on artificial intelligence that helps machines controlled by computers (power grids, robots) to "
       "survive attacks and failures", {2026: 1})


def editions():
    """year -> (dates, place, web, name of the conference that year)"""
    ws = yaml.safe_load((REPO / "data" / "workshops.yaml").read_text(encoding="utf-8"))
    out = {}
    for w in ws:
        name = re.search(r"\(as ((?:ICAC|ACSOS) \d{4})", w["place"]).group(1)
        out[w["year"]] = (w["dates"], re.sub(r"\s*\(as [^)]*\)", "", w["place"]), w["web"], name)
    return out


def which(book, first, title):
    for (b, lo, hi), target in BOOKS.items():
        if b == book and lo <= first <= hi:
            return target
    return None


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dblp", action="append", required=True)
    args = ap.parse_args()
    recs = collections.defaultdict(list)       # (workshop, year) -> [(page, kind, title, people, source)]
    seen_keys = set()
    for path in args.dblp:
        for f in read_tsv(path):
            f = f + [""] * (8 - len(f))
            if f[1] in seen_keys or f[2] == "Editorship":
                continue
            seen_keys.add(f[1])
            first = pages_of(f[5])[0]
            w = which(f[7], first, f[3])
            if w:
                t = clean_title(f[3])
                kind = next((k for s, k in TALKS.items() if t.lower().startswith(s)), "")
                recs[w].append((first, kind, t, html.unescape(f[4]).split(";"), f[7]))
    for line in (REPO / "data" / "sources" / "workshop-papers.tsv").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#") and not line.startswith("workshop\t"):
            wid, year, kind, title, people, pages, source = line.split("\t")
            first = int(pages.split("-")[0]) if pages else 0
            recs[wid, int(year)].append((first, "" if kind == "paper" else f"@{kind} ", title, people.split(";"),
                                         source))
    eds_of = editions()
    total = 0
    for wid, s in S.items():
        sub = REPO / wid / "data"
        (sub / "programs").mkdir(parents=True, exist_ok=True)
        for old in (sub / "programs").glob("*.txt"):
            old.unlink()
        spellings = collections.defaultdict(collections.Counter)
        for (w, y), rows in recs.items():
            if w == wid:
                for r in rows:
                    for a in r[3]:
                        name, _, pid = a.rpartition("#")
                        if pid:
                            spellings[pid][SUFFIX.sub("", name).strip()] += 1
        main_name = {p: sorted(c.items(), key=lambda x: (-x[1], x[0]))[0][0] for p, c in spellings.items()}
        pid_of = {}

        def person(a):
            name, _, pid = a.rpartition("#")
            shown = SUFFIX.sub("", name).strip()
            if not pid:
                return shown
            full = f"{main_name[pid]} {code(pid)}"
            pid_of[full] = pid
            return f"{shown} {{{full}}}"

        eds = []
        for k, year in enumerate(sorted({y for (w, y) in recs if w == wid} | LISTED.get(wid, set())), start=1):
            rows = recs.get((wid, year), [])
            dates, place, web, conf = eds_of[year]
            dates = s["days"].get(year, dates)
            num = s["first"].get(year)
            left, body = [], []
            for first, kind, t, people, _ in sorted(rows, key=lambda r: (r[0], r[2])):
                people = [person(a) for a in people if a]
                if FRONT.search(t) or not people:
                    left.append(f"# front matter or no authors, left out: {t}")
                else:
                    body.append(f"{kind}{t} | {'; '.join(people)}")
            prog = ""
            if body:
                prog = f"{wid}{year}.txt"
                books = sorted({r[4] for r in rows if r[4].startswith("conf/")})
                other = any(not r[4].startswith("conf/") for r in rows)
                head = [f"# {s['short'].split(' (')[0]} {year}" + (f" (workshop no. {num})" if num else "")
                        + f", held with {conf}"]
                if books:
                    head.append(f"# source: https://dblp.org/ ({', '.join(books)}; dblp XML dump https://dblp.org/xml/ of"
                                " 2026-12-03, read 2026-12-21)")
                if other:
                    head.append("# source: data/sources/workshop-papers.tsv (OpenAlex and the workshop's programme, read"
                                " 2026-12-21)")
                (sub / "programs" / prog).write_text("\n".join(head + left + body) + "\n", encoding="utf-8")
                total += len(body)
            if len(set(r[4] for r in rows)) == 1 and rows[0][4].startswith("conf/") and "/2009" in rows[0][4]:
                web = "https://dblp.org/db/conf/icac/"
            eds.append({"n": k, "year": year, "num": num, "dates": dates, "place": place, "web": web,
                        "program": prog, "conf": conf})
        write_meta(wid, s, eds, sub)
        write_people(sub, pid_of)
        print(f"{wid}: {sum(1 for e in eds if e['program'])} of {len(eds)} editions with papers")
    print(f"{len(S)} workshops, {total} papers and talks")


def write_meta(wid, s, eds, sub):
    short = s["short"]
    one = short.split(" (")[0]
    years = [e["year"] for e in eds]
    span = str(years[0]) if len(years) == 1 else f"{years[0]}-{years[-1]}"
    empty = [str(e["year"]) for e in eds if not e["program"]]
    gaps = "the programmes (sessions, session chairs, keynotes) of the workshops."
    if empty:
        gaps = f"the papers of {', '.join(empty)}; {gaps}"
    note = f"  {s['note']}\n" if s["note"] else ""
    atlas = (
        f"# Settings of the {short} atlas. The workshop was held only together with ICAC / ACSOS, so it has no\n"
        f"# repository of its own: it lives in the folder {wid}/ of the ICAC atlas, and its page is docs/{wid}/\n"
        f"# (build: ATLAS_SUB={wid}). Made by tools/import_workshops.py.\n"
        f"id: {wid}\n"
        f"short: {yaml.safe_dump(short, default_style='\"').strip()}\n"
        f"name: {yaml.safe_dump(s['name'], default_style='\"', width=1000).strip()}\n"
        "edition_word: workshop\n"
        "repo: https://github.com/ATLAS-science/ICAC_atlas\n"
        f"site: https://atlas-science.github.io/ICAC_atlas/{wid}/\n"
        "intro: >-\n"
        f"  Every circle is a person who gave a paper or a talk at {one}, the {s['name']}:\n"
        f"  {s['intro']}.\n"
        + note +
        "  It was held together with ICAC, the International Conference on Autonomic Computing (called ACSOS\n"
        f"  since 2020), in {span}, and has its own organizers and programme committee.\n"
        "  A line joins two people who wrote a paper together; a thicker line means more joint papers.\n"
        "  The authors have the ids of dblp, the computer science bibliography, where dblp knows them.\n"
        "# e-mail for suggestions and corrections, coded (base64) so that robots do not collect it;\n"
        "# the page shows it only when the button \"Suggestions & corrections\" is pressed\n"
        f"contact_code: {CONTACT}\n"
        "gaps: >-\n"
        f"  Not complete yet: {gaps}\n"
        "talks_note: >-\n"
        "  Keynotes and invited talks are shown with a label and counted apart from the papers; turn them off\n"
        "  with the box “talks, panels and session chairs”.\n")
    (sub / "atlas.yaml").write_text(atlas, encoding="utf-8")
    lines = [f"# All {short} workshops, held together with ICAC (ACSOS since 2020), at the same place, in the same week.",
             "#",
             "# n        entry number here (1, 2, 3...); the workshop's own number, where known, is in the comment",
             "# year     year it took place",
             "# dates    the workshop's own day where known, else the days of the conference",
             "# place    city and country: the place of the conference that year",
             "# web      the page of the conference or of the proceedings",
             "# program  the file in data/programs/ with its papers (\"\" = not in yet)",
             "# checked  true when dates and papers were read in the proceedings or the programme",
             "# host     the conference it was held together with: always ICAC / ACSOS (icac), so in the joint atlas",
             "#          its galaxy lies inside the ACSOS (ICAC) galaxy",
             ""]
    for e in eds:
        lines.append("- {n: %d, year: %d, dates: \"%s\", place: \"%s\", web: \"%s\", program: \"%s\", checked: %s, host: icac}"
                     % (e["n"], e["year"], e["dates"], e["place"], e["web"], e["program"],
                        str(bool(e["program"])).lower())
                     + f"   # {ordinal(e['num']) + ' ' + one + ', ' if e['num'] else ''}with {e['conf']}")
    (sub / "workshops.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_people(sub, pid_of):
    from atlas_lib import name_key
    path = sub / "people.yaml"
    text = path.read_text(encoding="utf-8") if path.exists() else (
        "# Our own checked decisions about people. Read by tools/build_atlas.py.\n"
        "# Almost every person here is a dblp person (tools/import_workshops.py writes the dblp id of every\n"
        "# author), so write here only what dblp gets wrong.\n#\n"
        "# same:      these ids are ONE person\n# different: these ids are DIFFERENT people\n"
        "# info:      extra facts for one person\n\nsame: []\ndifferent: []\ninfo:\n")
    head = text.split(MARK)[0].rstrip() + "\n"
    used = set()
    for p in (sub / "programs").glob("*.txt"):
        for m in re.finditer(r"\{([^}]+)\}", p.read_text(encoding="utf-8")):
            used.add(m.group(1))
    body = [f"  - {{id: {name_key(full)}, dblp: \"{pid}\"}}"
            for full, pid in sorted(pid_of.items(), key=lambda x: name_key(x[0])) if full in used]
    path.write_text(head + MARK + "\n" + "\n".join(body) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
