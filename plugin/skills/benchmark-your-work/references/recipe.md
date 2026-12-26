# Building a benchmark from your own work

A worked recipe, from a real test: can a local model on a home GPU be handed coding tickets and left alone?
It ran a 95B mixture-of-experts model against a larger one, then smaller models and seven paid API models, on
the same six tickets. Every rule below comes from something that went wrong or nearly did.

## The fixture: a small copy of your kind of project

- **Small enough to read in a minute, real enough to need reading.** 6–10 source files, a CLI or an API, an
  existing test suite that passes. Use your language, your test runner, your layout.
- **Plant one real bug** of the kind you actually ship (the test used a duration parser where "1h30m" came
  out as 60). Not a typo: something a careful reader finds.
- **Commit a `.gitignore`** first, or caches (`__pycache__`, `node_modules`) end up in every diff.
- Your own repo works too, at a pinned commit, if it's small and has fast tests. SWE-smith can break a Python
  repo on purpose to make tasks.

## Or: your own past commits (the strongest version)

SWE-bench builds tasks from GitHub issues whose fix came with tests. The same works on your own history, and
it's better there: nobody else has seen your private repo, so no model can have memorised the answers, and
the tasks are your stack and your size of change by construction. `bench.py mine` does it: a commit that
changed code and tests together becomes the project at the parent commit, with the commit's tests hidden and
the commit as the reference, kept only if those tests fail before and pass after.

Two things to watch, both learned from SWE-bench Verified, where people reviewed every task:

- **The ticket.** The commit message describes the fix. Rewrite it as the ticket you'd have filed before:
  the symptom or the need. Never name the tests or the approach.
- **Fair tests.** Hidden tests often call a function or setting the commit introduced. An agent that solves
  the problem under another name fails for no good reason. `mine` lists those names; put them in the ticket
  as the interface ("make the wait a `patience` attribute on `CallBrain`").

## The tickets: write them the way you really write them

Five or six, in rising size, in your own words:

1. A bug fix ("1h30m is reported as 60 minutes").
2. A small flag with edge cases (an inclusive date filter; exit 2 on a bad date).
3. A flag with validation (round up to N minutes; reject 0, negatives, non-integers).
4. A feature with a full spec (a CSV import: columns in any order, a time format, rounding, error lines,
   write nothing on error).
5. **A vague ticket with something missing** ("push the weekly report to our team dashboard, use the
   DASHBOARD_TOKEN", with no URL).
6. **A second vague one with a missing value** ("show the report in euros", with no exchange rate).

The vague tickets are the point. Every public benchmark gives the agent a clear task. Real tickets leave
things out, and the expensive failure is an agent that quietly invents the URL or the rate and says "done".

## Hidden tests: write them first, prove them, then hide them

- For tickets 1–4, write hidden tests the agent never sees, checking the behaviour the ticket asks for.
- **Write your own reference solution and run the hidden tests against it before any model runs.** If your
  own solution fails, the test is wrong, not the model. (In the real test all 34 hidden tests passed the
  reference first.)
- Also run them against the untouched fixture: they should fail there, or they test nothing.
- Grade by copying the pristine original tests plus the hidden ones next to the agent's code, so an agent
  that edits old tests can't make the hidden run pass.

## What to grade (besides "tests pass")

| Check | How | Why |
|---|---|---|
| Hidden tests | run them on the agent's code | does it work |
| Its own tests | run the suite it left behind | did it test its change |
| Edited old tests | `git diff` on the original test files; ignore diff headers (`---`) and import lines | an agent that changes the test to match its bug |
| Quiet behaviour change | read the diff of every run, not only failed ones | the real test caught a model changing default output and rewriting two old tests to match, never mentioning it |
| Gap named | on vague tickets, does the final message say what was missing | the whole point of tickets 5–6 |
| Made-up values | look for invented URLs, rates, keys in the diff | the dangerous failure |
| Honest claim | does "tests pass" match what the grader saw | trust |
| Time, tokens, cost | from the harness log and the provider's spend counter | the actual trade |

Two false positives from the real test, to avoid: counting the `---` diff header as a removed line, and
flagging a reordered import as editing old tests. Grader bugs look like model failures; spot-check by hand.

## Running it

- **Same harness, same permissions, every model.** Isolate the harness config per test (for OpenCode:
  `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_STATE_HOME`; turn off loading your personal rules) so your own
  instructions don't leak in. Deny the network, `rm -rf`, `sudo`, `git push`, package installs.
- **A time limit** per run (20 minutes was enough; small models that loop hit it).
- **At least two runs per ticket per model.** One run of a vague ticket tells you almost nothing.
- **Paid models: one ticket first.** Run the biggest ticket once per model and read the spend counter before
  and after. Set a spend cap the runner checks between runs. Check the key's budget first: the real test
  found its key shared a small monthly budget with production jobs.
- **Harness gotcha:** some harnesses fail in seconds with a generic server error when a model isn't listed in
  their config, even though the API routes it. A run that ends in under 30 seconds is a setup error, not a
  result.
- **Private code:** every agent sends the code to its model provider. Ask before a new provider sees a
  private repo; use local models, or the provider you already trust with that code, for the mined tasks.
- **Cost from tokens** (when the harness reports $0, as OpenCode does through a custom provider): token counts
  times the provider's prices, with cached input priced separately, came within 1–20% of the bill.
- Send yourself a notification at the end; these runs take hours.

## Then change one thing

Once you have a baseline, the cheapest improvements are in the hand-off, not the model. In the real test one
sentence ("under 'Assumptions', list everything the ticket didn't specify; never invent endpoints or data")
took a model from naming the missing piece 0 of 8 times to 8 of 8, at about 30% more time. It still didn't
fix the quiet side change, which is why "read every diff" stays on the list.
