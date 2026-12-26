Feature: round each entry up for billing.

Some clients bill in 15-minute blocks. Add `--round-up N` to `tally report`: before summing, round each entry's minutes up to the next multiple of N (an entry of exactly 30 minutes with N=15 stays 30). The rounded minutes are used for both the hours and the amount in the report. Without the flag nothing changes. N must be a positive whole number; for 0, a negative number or anything else, print a clear error and exit with code 2. Add tests.
