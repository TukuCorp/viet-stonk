#!/usr/bin/env bash
# trials.tsv keeps every row it had at 4179392, and no row added since touches 2025+.
set -eu
old=$(git show 4179392:trials.tsv | wc -l)
diff <(git show 4179392:trials.tsv | tr -d '\r') <(head -n "$old" trials.tsv | tr -d '\r')
tail -n +$((old + 1)) trials.tsv | awk -F'\t' '$8 >= "2025-01-01" {bad=1; print "OOS row: " $0} END {print "added_rows=" NR; exit bad}'
