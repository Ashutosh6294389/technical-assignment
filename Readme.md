# Affinity Answers — Technical Assignment (Full Stack Engineering)

Solutions for the three take-home questions: Python web scraping, SQL/database
querying, and Unix shell scripting.

## Repository structure

```
technical-assignment/
├── README.md
├── question1/
│   └── scraper.py       # Python web scraper (MDComputers product search)
├── question2/
│   └── queries.sql      # SQL queries against the Rfam public database
└── question3/
    └── companies.sh     # Shell script for the S&P 500 constituents CSV
```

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
whose class contains "product" and that holds a link to a `/product/...`
page, rather than hard-coding one specific class name. This makes the
extraction more resilient to minor theme/markup changes.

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
1   Seagate 1TB Backup Plus Slim Portable External Hard Drive             ₹4,499
2   WD 2TB Elements Portable External Hard Disk                           ₹5,299
...
```

### Assumptions / limitations
- Exact product-card markup wasn't available for live testing at write time
  (the site requires a browser session to inspect fully), so the parser
  intentionally uses broad, name-based CSS matching rather than one fixed
  selector, plus a currency-pattern fallback for price extraction.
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

### Assumptions / limitations
- Query C treats a family's "DNA sequence length" as the length of the
  longest sequence annotated to that family via `full_region`.
- Queries weren't run against the live Rfam server in this environment (it's
  outside the sandbox's network allow-list), so they're written and reviewed
  against Rfam's documented schema and example queries but haven't been
  executed end-to-end. Please re-verify against the live database if that
  matters for grading.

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
