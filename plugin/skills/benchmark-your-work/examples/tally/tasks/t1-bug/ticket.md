Bug: hours are under-reported when an entry has both hours and minutes.

I logged `2026-12-01 1h30m acme design review` and `tally report` shows 1h00m for that day instead of 1h30m, so I under-billed acme. Entries like `2h` or `45m` look right. Please fix it and add a test so it doesn't come back.
