Feature: filter the report by date.

Add `--since YYYY-MM-DD` and `--until YYYY-MM-DD` options to `tally report`. Both are optional and inclusive, and they can be combined with each other and with `--client`. If a date isn't a valid YYYY-MM-DD date, tally should print a clear error and exit with code 2. Update the README usage line too, and add tests.
