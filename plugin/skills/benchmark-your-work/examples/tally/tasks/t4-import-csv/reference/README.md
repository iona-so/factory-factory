# tally

Track billable time in a plain text file and turn it into a report per client.

## Log format

One entry per line: `DATE DURATION CLIENT NOTE...`

```
# lines starting with # are ignored
2026-12-01 1h30m acme design review
2026-12-02 45m acme emails
2026-12-02 2h globex migration
```

Durations are written with `h` and `m`, e.g. `2h`, `45m`, `1h30m`.

## Rates

`rates.json` maps each client to an hourly rate:

```json
{"acme": 120, "globex": 95.5}
```

## Usage

```
python -m tally report LOG [--rates rates.json] [--client NAME]
python -m tally import-csv CSV LOG
```

`import-csv` reads a CSV export with a header row containing `Start date`
(`YYYY-MM-DD`), `Duration` (`HH:MM:SS`, rounded to the nearest minute and
skipped when it rounds to zero), `Client` (lower-cased, spaces become `-`) and
`Description` (the note), in any order. Bad rows abort the whole import and are
reported to stderr as `line N: <reason>`.

Run the tests with `pytest`.
