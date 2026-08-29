#!/usr/bin/env bash
#
# companies.sh — Unix Shell Scripting (Question 3)
#
# Downloads the S&P 500 constituents CSV from a URL supplied as a
# command-line argument, extracts each company's name, headquarters
# location, and founding year, and displays them sorted by founding
# year.
#
# Usage:
#   ./companies.sh "DATASET_URL"
#
# Example:
#   ./companies.sh "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"

set -euo pipefail

# ----------------------------------------------------------------------------
# 1. Validate input
# ----------------------------------------------------------------------------
if [[ $# -lt 1 ]]; then
    echo "Error: missing required CSV URL argument." >&2
    echo "Usage: $0 <CSV_URL>" >&2
    exit 1
fi

dataset_url="$1"
temp_csv="$(mktemp /tmp/sp500_companies.XXXXXX.csv)"

# Always clean up the temp file, however the script exits.
trap 'rm -f "$temp_csv"' EXIT

# ----------------------------------------------------------------------------
# 2. Retrieve the CSV data from the supplied URL
# ----------------------------------------------------------------------------
if ! curl --fail --silent --show-error --location "$dataset_url" --output "$temp_csv"; then
    echo "Error: failed to retrieve the dataset from '$dataset_url'." >&2
    exit 1
fi

if [[ ! -s "$temp_csv" ]]; then
    echo "Error: the downloaded file is empty." >&2
    exit 1
fi

# ----------------------------------------------------------------------------
# 3. Extract company name, headquarters location, and founding year,
#    then sort by founding year.
#
#    - CSV fields are split with a small hand-written parser (split_csv)
#      instead of a plain `split(line, arr, ",")`, so a comma inside a
#      quoted field (e.g. "Cambridge, Massachusetts") is not mistaken
#      for a field separator. This is written in plain POSIX awk (no
#      gawk-only extensions like FPAT) so it also works with mawk/nawk.
#    - Column positions are looked up by header name (rather than a
#      hard-coded index) so the script keeps working even if the
#      dataset's column order changes.
#    - The "Founded" field sometimes carries extra notes (e.g.
#      "1888 (1989)"); only the first 4-digit year is kept for
#      sorting/display.
# ----------------------------------------------------------------------------
awk '
    # Splits one CSV line into the `fields` array, treating text inside
    # double quotes as a single field even if it contains commas.
    # Returns the number of fields found.
    function split_csv(line, fields,    n, i, ch, field, in_quotes) {
        n = 0
        field = ""
        in_quotes = 0
        for (i = 1; i <= length(line); i++) {
            ch = substr(line, i, 1)
            if (ch == "\"") {
                in_quotes = !in_quotes
            } else if (ch == "," && !in_quotes) {
                fields[++n] = field
                field = ""
            } else {
                field = field ch
            }
        }
        fields[++n] = field
        return n
    }

    NR == 1 {
        header_count = split_csv($0, header)
        for (i = 1; i <= header_count; i++) {
            col = tolower(header[i])
            if (col == "security" || col == "name" || col == "company")
                name_idx = i
            else if (col == "headquarters location" || col == "location" || col == "headquarters")
                loc_idx = i
            else if (col == "founded" || col == "founding year" || col == "year founded")
                founded_idx = i
        }
        if (name_idx == 0 || loc_idx == 0 || founded_idx == 0) {
            print "Error: could not locate the expected name/location/founded columns in the CSV header." > "/dev/stderr"
            exit 1
        }
        next
    }

    NF == 0 { next }  # skip blank lines

    {
        split_csv($0, row)
        name     = row[name_idx]
        location = row[loc_idx]
        founded  = row[founded_idx]

        year = "N/A"
        if (match(founded, /[0-9][0-9][0-9][0-9]/)) {
            year = substr(founded, RSTART, RLENGTH)
        }

        printf "%s\t%s\t%s\n", year, name, location
    }
' "$temp_csv" | sort -t"$(printf '\t')" -k1,1n | awk -F'\t' '
    BEGIN {
        printf "%-6s %-40s %-40s\n", "Year", "Company", "Headquarters Location"
        print "--------------------------------------------------------------------------------------"
    }
    {
        printf "%-6s %-40s %-40s\n", $1, $2, $3
    }
'