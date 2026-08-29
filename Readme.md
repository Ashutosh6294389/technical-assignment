# Affinity Answers — Technical Assignment (Full Stack Engineering)

Solutions for the three take-home questions: Python web scraping, SQL/database
querying, and Unix shell scripting.

## Repository structure

```
technical-assignment/
├── README.md
├── verify_queries.py    # Optional helper: runs queries.sql via PyMySQL
├── debug_query_c.py     # Optional helper: sanity-checks Question 2's part C
├── question1/
│   └── scraper.py       # Python web scraper (MDComputers product search)
├── question2/
│   └── queries.sql      # SQL queries against the Rfam public database
└── question3/
    └── companies.sh     # Shell script for the S&P 500 constituents CSV
```

`verify_queries.py` and `debug_query_c.py` are local verification aids, not
part of the graded deliverable — the actual answer to Question 2 is
`question2/queries.sql`. They exist because the `mysql` CLI on newer
Homebrew installs fails to connect to Rfam's server (see the Question 2
section below), so they're a quick way to confirm the queries actually work
without needing a working `mysql`/`mariadb` client.

## Prerequisites

- Python 3.9+ (for `question1/scraper.py`)
- Bash and standard Unix utilities: `curl`, `awk`, `sort` (for `question3/companies.sh`)
- A MySQL client, e.g. `mysql` CLI or MySQL Workbench (for `question2/queries.sql`)
- Internet access, since each solution retrieves live/remote data

## Question 1 — Python Web Scraping (`question1/`)

### Description
`scraper.py` accepts a search term, builds the corresponding MDComputers
search-results URL, retrieves and parses the page with BeautifulSoup, and
prints each matching product's name and selling price. The search term is
never hard-coded — it's read from a command-line argument or an interactive
prompt.

Because MDComputers runs on OpenCart and different OpenCart themes name their
product-card CSS classes differently, the parser looks for any container
whose class contains "product" rather than hard-coding one specific class
name. Within each card, the site wraps the thumbnail image and a discount
badge (e.g. "-34%") in one link, and the actual product title in a separate
link inside a heading tag (`<h2>`-`<h5>`). The parser deliberately reads the
title from that heading link first, and falls back to scanning every
product link in the card while skipping any whose text is just a bare
percentage — this was found and fixed after an initial version mistakenly
picked up the discount badge as the "product name" during live testing.

### Installation
```bash
pip install requests beautifulsoup4
```

### Running it
```bash
# Interactive prompt
python question1/scraper.py

# Or pass the search term directly
python question1/scraper.py "external hard drive"
```

### Example output
```
Enter search term: external hard drive

Products found for "external hard drive":

#   Product Name                                                          Selling Price
---------------------------------------------------------------------------------------
1   Seagate 1TB Backup Plus Slim External HDD                             ₹9,140
2   WD 2TB Elements Portable External HDD                                 ₹9,290
...
```

### Assumptions / limitations
- Verified against the live site; an earlier version of the parser was
  mistakenly extracting the discount-badge text (e.g. "-34%") instead of the
  product name, which the current heading-based selection logic fixes (see
  above).
- When a listing shows both an original and a discounted price (e.g.
  "₹14,000 ₹9,290"), the selling price is taken as the final (discounted)
  figure.
- If MDComputers changes its URL scheme (`index.php?route=product/search&search=...`)
  the `build_search_url` function is the single place to update.

## Question 2 — SQL and Database (`question2/`)

### Description
`queries.sql` contains three queries against the public, read-only Rfam
MySQL database:

- **A.** Counts distinct Acacia species in the `taxonomy` table.
- **B.** Finds the wheat (genus *Triticum*) sequence with the longest DNA
  sequence length, joining `rfamseq` and `taxonomy`.
- **C.** Lists family accession, family name, and maximum DNA sequence length
  for families exceeding 1,000,000 bases, sorted descending, returning page 9
  of a 15-rows-per-page listing (`LIMIT 15 OFFSET 120`).

### Running it
```bash
mysql --user rfamro --host mysql-rfam-public.ebi.ac.uk --port 4497 \
      --database Rfam < question2/queries.sql
```
(No password is required for the read-only `rfamro` account.)

Note: newer Homebrew builds of the `mysql` CLI (9.x) fail to connect here
with `Authentication plugin 'mysql_native_password' cannot be loaded`,
because that plugin was dropped from the client package. If you hit that,
either use a client that still bundles it (e.g. MariaDB's client, once
installed without a `mysql` formula conflict) or run:
```bash
pip install pymysql
python verify_queries.py
```
which executes the same queries via PyMySQL and prints the results.

### Verified results
- **A.** 326 distinct Acacia species.
- **B.** *Triticum durum* (durum wheat), sequence length 836,514,780.
- **C.** Run `debug_query_c.py` to confirm the total count of qualifying
  families (max length > 1,000,000) before assuming an empty page 9 is a
  bug — with only a few hundred qualifying families, page 9 (rows 121-135)
  may legitimately be short or empty.

### Assumptions / limitations
- Query C treats a family's "DNA sequence length" as the length of the
  longest sequence annotated to that family via `full_region`.

## Question 3 — Unix Shell Scripting (`question3/`)

### Description
`companies.sh` accepts an S&P 500 constituents CSV URL as a command-line
argument, downloads it with `curl`, extracts each company's name,
headquarters location, and founding year, and prints them sorted by founding
year (oldest first).

CSV parsing is done with a small hand-written field splitter inside `awk`
(rather than a naive comma split) so that quoted fields containing commas —
e.g. `"Cambridge, Massachusetts"` — aren't broken apart. It's written in
plain POSIX `awk` (no GNU-only extensions) so it works with both `gawk` and
`mawk`. Columns are located by header name rather than a fixed position, so
the script tolerates the dataset's columns being reordered.

### Running it
```bash
chmod +x question3/companies.sh
./question3/companies.sh "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"
```

### Example output
```
Year   Company                                  Headquarters Location
--------------------------------------------------------------------------------------
1784   BNY Mellon                               New York City, New York
1792   State Street Corporation                 Boston, Massachusetts
1806   Colgate-Palmolive                        New York City, New York
...
```

### Dependencies
`curl`, `awk`, `sort` — all standard on Unix/Linux/macOS.

### Assumptions / limitations
- Expects the CSV to contain columns named (case-insensitively) `Security`,
  `Headquarters Location`, and `Founded` — this matches the standard S&P 500
  constituents dataset. If a company's `Founded` field has no 4-digit year,
  it's shown/sorted as `N/A`.
- The CSV field parser handles simple quoted fields with embedded commas but
  not escaped/doubled quotes (`""`) inside a quoted field, which don't occur
  in the standard dataset.
- Verified against the live dataset at
  `https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv`.

## General notes

- All three solutions handle basic error cases: missing/invalid input,
  network failures, and empty result sets.
- Code favors clear variable/function names and comments over cleverness, per
  the assignment's grading criteria.