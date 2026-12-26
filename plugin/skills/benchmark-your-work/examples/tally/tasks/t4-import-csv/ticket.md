Feature: import a CSV export from my old time tracker.

Add a command: `python -m tally import-csv CSV LOG`. It reads the CSV and appends the entries to LOG in tally's log format (one entry per line, `DATE DURATION CLIENT NOTE`).

The CSV:
- The first row is a header. It has the columns `Start date`, `Duration`, `Client` and `Description`, in any order, maybe with other columns too.
- `Start date` is `YYYY-MM-DD`.
- `Duration` is `HH:MM:SS`. Round to the nearest minute; exactly 30 seconds rounds up. Entries that round to 0 minutes are skipped.
- `Client` becomes lowercase with spaces replaced by `-` (so `Acme Corp` becomes `acme-corp`).
- `Description` may contain commas (quoted, as usual in CSV). It becomes the NOTE.
- Blank rows are skipped.

Write the duration as `XhYm`, or `Xh` when there are no minutes, or `Ym` when there are no hours: `1h30m`, `2h`, `45m`.

On success print `imported K entries` (K = the number of lines written) and exit 0. If any row is bad (a bad date, a bad duration or an empty client), don't write anything: print one line per bad row to stderr, as `line N: <reason>` where N is the row's line number in the CSV file (the header is line 1), and exit 1.

Add tests.
