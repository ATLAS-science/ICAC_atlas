# ACSOS (ICAC) Authors Atlas

**Open the atlas: https://atlas-science.github.io/ICAC_atlas/**

A map of the people of **ICAC, the International Conference on Autonomic Computing**, called **ACSOS, the IEEE
International Conference on Autonomic Computing and Self-Organizing Systems**, since 2020: the meeting on
computer systems that manage themselves. Such a system tunes, repairs, protects and organizes itself, with
little help from people (for example, a data centre that switches off servers when there is little work).

- Every circle is a person who wrote a paper at the conference.
- A line joins two people who wrote a paper together. A thicker line means more joint papers.
- People linked by a chain of co-authors (a co-author of a co-author, and so on) form a *group*.
  The colours show the largest groups.

Click a circle to see the person's papers and co-authors.
Type a name or a word of a title in the search box.

## One conference, two names

ICAC began in 2004 in New York and met every year until 2019. In 2020 it was joined with another conference, SASO
(Self-Adaptive and Self-Organizing Systems, 2007-2019), into **ACSOS**. The atlas shows ICAC 2004-2019 and
ACSOS 2020 and later as one conference, counted in one row: ICAC 2004 is number 1, ACSOS 2020 is number 17,
ACSOS 2026 is number 23. SASO was a conference of its own, so its papers are not here.

## What is inside

The atlas has the papers of every meeting from 2004 to 2026.
The exact numbers of the current build are in [`data/stats.json`](data/stats.json).

- **Papers**: the papers of the proceedings, also the short papers, and, for ACSOS, the vision, artifact and
  doctoral symposium papers of the companion book.
- **Posters**: the short texts of the poster and demo sessions are counted as **posters**, apart from the papers;
  a text that calls itself a demo is counted as a **demonstration**.
- **Industry papers**: the papers of the industry sessions (ICAC 2010) and of "ACSOS in Practice" are counted apart.
- **Talks**: keynotes, invited talks, tutorials, panels and the talks of "ACSOS In Practice" are shown with a
  label and counted apart from the papers.
- **Workshops**: the books of 2015-2017 and the companion books of ACSOS also hold the workshops held with the
  conference (SISSY, eCAS, SeAC ...). They have their own organizers and programme committees, so they are not
  counted here.

## Where the data come from

- **Papers and authors**: from **dblp**, the computer science bibliography: https://dblp.org/db/conf/icac/ and
  https://dblp.org/db/conf/acsos/, read from the dblp XML dump (https://dblp.org/xml/). `tools/import_dblp.py` turns
  this into one text file per year in [`data/programs/`](data/programs/).
- **Completeness check**: every year was compared once with OpenAlex (https://openalex.org/, all records whose DOI
  belongs to the proceedings of the year); 2013 and 2014 (USENIX, no DOI) with the programme. dblp lists every paper.
- **Programmes**: sessions, session chairs, keynotes, tutorials and panels from the programme pages of each year
  (the conference sites, or their copies on https://web.archive.org/), one file per year in
  [`data/programme/`](data/programme/), added to the year files by `tools/add_programme.py`.
- **Dates and places**: the dblp records of the proceedings and the lists of past meetings on the conference sites.
  They are in [`data/workshops.yaml`](data/workshops.yaml).

## How a person is found

dblp gives every author an id of their own and keeps people with the same name apart
("Gang Li 0001", "Gang Li 0015"). The atlas follows dblp exactly: one dblp person is one circle,
and the circle links to the person's dblp page. If dblp is wrong (one person split in two, or two
people joined), the fix is a line in [`data/people.yaml`](data/people.yaml). Even better, tell dblp,
so that every user of dblp gets the fix.

## Workshops held together with the conference

Every workshop with its own organizers and programme committee that was held only together with ICAC / ACSOS
has a small atlas of its own, in a folder of this repository (data in `<folder>/data/`, page in
`docs/<folder>/`, built with `ATLAS_SUB=<folder> python3 tools/build_atlas.py`). The data are written by
`tools/import_workshops.py` from dblp (the workshop books, and the books that hold the conference and its
workshops together, split by their pages) and from `data/sources/workshop-papers.tsv` (workshop books that
dblp does not have). In the joint atlas of all conferences each workshop is a galaxy of its own inside the
ACSOS (ICAC) galaxy.
Workshops that also met with other conferences (VTDC, SISSY, eCAS, AMGCC, Feedback Computing and others) get
atlases of their own in other repositories.

| Workshop | Full name | Years | Folder |
|---|---|---|---|
| [ACDC](https://atlas-science.github.io/ICAC_atlas/acdc/) | Workshop on Automated Control for Datacenters and Clouds | 2009 | [`acdc/`](acdc/) |
| [BADS](https://atlas-science.github.io/ICAC_atlas/bads/) | Workshop on Bio-Inspired Algorithms for Distributed Systems | 2009, 2010, 2011 | [`bads/`](bads/) |
| [GMAC](https://atlas-science.github.io/ICAC_atlas/gmac/) | Workshop on Grids Meets Autonomic Computing | 2009, 2010 | [`gmac/`](gmac/) |
| [ACE](https://atlas-science.github.io/ICAC_atlas/ace/) | Workshop on Autonomic Computing in Economics | 2011 | [`ace/`](ace/) |
| [IEEMC](https://atlas-science.github.io/ICAC_atlas/ieemc/) | Workshop on E-Energy Market Challenge | 2011 | [`ieemc/`](ieemc/) |
| [OC](https://atlas-science.github.io/ICAC_atlas/oc/) | Workshop on Organic Computing | 2011 | [`oc/`](oc/) |
| [FederatedClouds](https://atlas-science.github.io/ICAC_atlas/fedclouds/) | Workshop on Cloud Services, Federation, and the 8th Open Cirrus Summit | 2012 | [`fedclouds/`](fedclouds/) |
| [MBDS](https://atlas-science.github.io/ICAC_atlas/mbds/) | Workshop on Management of Big Data Systems | 2012, 2013 | [`mbds/`](mbds/) |
| [Self-IoT](https://atlas-science.github.io/ICAC_atlas/selfiot/) | International Workshop on Self-Aware Internet of Things | 2012, 2013, 2015 | [`selfiot/`](selfiot/) |
| [ESOS](https://atlas-science.github.io/ICAC_atlas/esos/) | Workshop on Embedded Self-Organizing Systems | 2013 | [`esos/`](esos/) |
| [DAS](https://atlas-science.github.io/ICAC_atlas/das/) | Workshop on Distributed Adaptive Systems | 2015, 2016 | [`das/`](das/) |
| [MRT-ICAC](https://atlas-science.github.io/ICAC_atlas/mrt/) | International Workshop on Models@run.time for Self-Aware Computing Systems | 2016, 2017 | [`mrt/`](mrt/) |
| [SOSeMC](https://atlas-science.github.io/ICAC_atlas/sosemc/) | Workshop on Self-Organizing Self-Managing Clouds | 2016, 2017 | [`sosemc/`](sosemc/) |
| [SeAC (MRT-SeAC)](https://atlas-science.github.io/ICAC_atlas/seac/) | Workshop on Self-Aware Computing | 2017, 2018, 2019, 2020, 2021 | [`seac/`](seac/) |
| [EMSAC](https://atlas-science.github.io/ICAC_atlas/emsac/) | Workshop on Evaluations and Measurements in Self-Aware Computing Systems | 2019 | [`emsac/`](emsac/) |
| [SPS](https://atlas-science.github.io/ICAC_atlas/sps/) | International Workshop on Self-Protecting Systems | 2019, 2020, 2021, 2022 | [`sps/`](sps/) |
| [AI4AS](https://atlas-science.github.io/ICAC_atlas/ai4as/) | International Workshop on Artificial Intelligence for Autonomous Computing Systems | 2023, 2024, 2025, 2026 | [`ai4as/`](ai4as/) |
| [ASMECC](https://atlas-science.github.io/ICAC_atlas/asmecc/) | Workshop on Autonomic and Self-* Management for the Edge-Cloud Continuum | 2023 | [`asmecc/`](asmecc/) |
| [SaSSO](https://atlas-science.github.io/ICAC_atlas/sasso/) | International Workshop on Sustainable and Scalable Self-Organisation | 2023, 2024, 2025, 2026 | [`sasso/`](sasso/) |
| [DAT](https://atlas-science.github.io/ICAC_atlas/dat/) | International Workshop on Digital Twin-enabled Autonomous Systems and Agents | 2025 | [`dat/`](dat/) |
| [AICR-ACS](https://atlas-science.github.io/ICAC_atlas/aicracs/) | International Workshop on AI-Driven Cyber-Resilience for Autonomous Cyber-Physical Systems | 2026 | [`aicracs/`](aicracs/) |

## Not in yet

- The posters of 2012, 2014 and 2019 that were not printed in the proceedings; the speakers of the tutorials of 2019.
- Workshops of 2004-2014 whose papers were never put in a bibliography (HotAC, DANMS, AMACS and others).
- Affiliations.

## One of several conference atlases

This atlas is built with the same tools and the same data format as the other conference atlases
(for example the [IWLS Authors Atlas](https://github.com/ATLAS-science/IWLS_ATLAS)). Every build also writes
[`docs/exchange.json`](docs/exchange.json) in the shared format described in
[`CONFERENCE-ATLAS.md`](CONFERENCE-ATLAS.md), so that a combined atlas can follow one person
across conferences.

## Files

| File | What it is |
|---|---|
| `data/atlas.yaml` | settings of this atlas: name, links, texts of the page |
| `data/programs/icac<year>.txt` | the papers of one conference ([format](data/programs/README.md)) |
| `data/programme/icac<year>.json` | sessions, chairs, keynotes, tutorials and panels read from the programme of one conference |
| `data/workshops.yaml` | number, year, dates and place of every meeting |
| `data/people.yaml` | fixes to dblp, and the dblp id of every person |
| `data/authors.csv` | one line per person: name, papers, co-authors, group |
| `data/papers.csv` | one line per paper |
| `data/layout.json` | positions of the circles (kept between builds) |
| `docs/index.html`, `docs/atlas.js` | the web page (served by GitHub Pages) |
| `docs/exchange.json` | all data in the shared format of the conference atlases |
| `tools/` | the scripts below |

## Building it again

```
pip install -r requirements.txt
python3 tools/import_dblp.py --dblp dblp-icac-all.tsv
                                       # the papers (see the top of the script for the input file)
python3 tools/add_programme.py         # the sessions, chairs, keynotes, tutorials and panels
python3 tools/check_atlas.py           # are the data files correct?
python3 tools/build_atlas.py           # build docs/atlas.js, docs/exchange.json, data/*.csv, data/stats.json
python3 tools/build_atlas.py --layout  # the same, with new positions for everyone
```

The page uses [vis-network](https://visjs.github.io/vis-network/) for the drawing.

## Visit counter

The page counts visits with [GoatCounter](https://www.goatcounter.com/). It sets no cookies and
stores no personal data: only the page, the site a visitor came from, the country, the browser
and the screen size.
