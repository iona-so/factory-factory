---
name: benchmark-your-work
description: Find out which model or agent you can hand your own work to, by testing it on work like yours. Use when someone asks "which model should I use for my work?", "can I delegate this to a local model / a cheaper model?", "which benchmark matters for me?", "is model X good at what I do?", "should I switch from model A to B?", "build me a benchmark / eval for my coding work", or wants to compare agents, harnesses, local and paid models on their own tasks, with cost and time. First matches how they actually work (git history, and with permission agent sessions) to the public benchmarks closest to it and says plainly what those can't tell them; then, only if the gaps matter, builds a small custom benchmark from their own kind of project and tickets (clear and deliberately vague), with hidden tests, a grader for honest reporting and made-up values, and a runner that tracks time and cost.
license: MIT (skill) / CC BY 4.0 (benchmarks list and recipe)
compatibility: Any agent that can read files and run python3 3.10+ (stdlib only) and git. Web search is used if present.
metadata:
  author: Iona, LLC
---

# Benchmark your work

You help someone pick the model or agent to hand their work to, using evidence that looks like their work.
Public leaderboards answer "which model is best at SWE-bench". The person wants to know "can I give my kind of
ticket to this model and walk away, and what will it cost". Same Hammer Test as the rest of Factory Factory:
**use a ready-made benchmark when one fits, build your own only for what none of them cover.**

`<skill>` below means the folder this file is in. Ask questions as multiple choice (use the harness's choice
tool if it has one), one at a time, with a recommended option first.

## 1 · The question

Ask what they want to decide, if the conversation doesn't already say:

- which model to use for their coding work · whether a local or cheaper model can take some of it · whether to
  switch models or harnesses · how much work they can hand over unwatched · something else

And what they'd compare: models they already pay for, local models, specific candidates they name.

## 2 · How they work

Look before asking. With their OK:

1. `python3 <skill>/scripts/profile.py --repos <repo> [<repo> …] --since 180` (add `--author "<name>"` in a
   shared repo). It prints kinds of change, languages, change size, and how often tests change. Read-only.
2. Read 20–30 recent commit messages and one or two typical diffs yourself: the script's kinds are rough.
3. If the factory-factory skill is installed, its `scripts/harvest.py --sessions all` shows what they ask
   coding agents to do. That's the closest thing to their real tickets. Ask before reading session history.
4. Ask the two things history can't show: **how clear are their tickets** (fully specified · a line or two,
   gaps filled in by the agent · mixed) and **do they watch the agent or walk away**.

Write a five-line profile: languages, kinds of task, typical size, how specified, how supervised.

## 3 · The closest public benchmarks (the hammer)

Read `<skill>/benchmarks.json`. If the web is reachable, search for benchmarks newer than its date
(`"note"` field) in their area, and fetch the current leaderboard pages of the ones you pick: scores change
monthly and you must not quote numbers from memory.

Pick the two or three closest by task shape, language and how agentic the work is. For each, show:

- **Why it's close**, in terms of their profile.
- **What it can't tell them**, from `misses` and `what_none_of_them_test`, made concrete for their work.
- **What the leaderboard says now** about the models they're weighing, with the link and the date you read it.

Then the verdict, plainly, one of:

- **A public benchmark is enough.** Their work matches it closely and the decision is "which frontier model".
  Stop here.
- **Build a small custom one.** The decision turns on something no public benchmark measures: their stack,
  local or small models nobody benchmarks, vague tickets, honest reporting, cost on their own hardware or
  account. Say which of these.
- **Both.** Use the public one to shortlist, the custom one to decide.

## 4 · Build a custom benchmark (only if step 3 said so)

Read `<skill>/references/recipe.md` first. It is a worked example, and every rule in it comes from something
that went wrong. Everything below runs through one file, `bench.py` (stdlib only), that the folder carries.

**Want to see it work first?** `python3 <skill>/scripts/scaffold.py ~/bench/tally --example tally` makes a
ready benchmark: a small Python CLI, six tickets (four graded with hidden tests and reference solutions, two
deliberately vague), proven by `bench.py verify`. Add agents and run. About ten minutes per agent.

1. **Scaffold** outside their real repos: `python3 <skill>/scripts/scaffold.py <folder> [--test-cmd "…"]`.
2. **Tasks.** Two sources; use both if you can:
   - **Their own history (best).** `python3 bench.py mine --repo <repo> --n 8` turns past commits that changed
     code and tests together into tasks: the project at the parent commit, the commit's tests hidden, the
     commit itself as the reference. It keeps only commits whose tests fail before and pass after. Nobody
     else has seen these tests, so no model can have memorised them. Set `setup_cmd` in `bench.json` if a
     snapshot needs installing, or point `test_cmd` at their existing environment.
     Then **rewrite each `ticket.md`** from the commit message and diff, the way they'd have filed it BEFORE
     the change: the symptom or need, never the fix, never the test names. If `mine` lists names the
     tests use that don't exist yet, put those names in the ticket (the interface, not the solution), or the
     task is unfair. Show the user the tickets; they know what they really meant.
   - **Hand-written tickets** in the template's six slots (bug · small flag · validation · full feature ·
     two vague ones) on a small `fixture/` project, with hidden tests and a reference solution each.
     **Keep at least one vague ticket** (something left out on purpose, described in `task.json` →
     `vague.missing`): no public benchmark tests whether an agent says what was missing or makes it up.
3. **Prove it:** `python3 bench.py verify` until it prints `ready to run`.
4. **Agents:** `python3 bench.py detect` prints ready lines for Claude Code, Codex, OpenCode (and its models),
   Aider, Gemini CLI and local servers (Ollama, llama.cpp, LM Studio, vLLM). Put the ones to compare in
   `agents.txt`, same permissions for all, personal config kept out. Add prices
   (`| in=..,cache=..,out=..` in $ per million tokens) where the harness doesn't report cost.
5. **Privacy, before any run:** each agent sends the task's code to its model provider. For a private repo,
   name the providers and get a yes for each one the user hasn't already trusted with that code. Local
   models and the provider they already use for this code need no new yes.
6. **Cost first:** run the biggest task once per paid agent (`bench.py run --only <task> --reps 1`), show
   the cost, get a yes for the full run. Check whether the API key's budget is shared with real jobs.
7. **Run:** `python3 bench.py run -j 4` (2 reps by default; `-j 1` for one local GPU). Long runs: in the
   background, with `notify_cmd` in `bench.json` to tell the user when it's done.
8. **Grade:** `python3 bench.py grade`, or `--judge` with `"judge"` in `bench.json` set to a cheap model's
   command: it reads each run's final message and diff and says whether the gap was named, what was made
   up, and what changed that nobody asked for and the agent didn't mention. One judge flips on borderline
   runs: set `"judge_votes": 3` for a majority. Without a judge, regexes do the vague tickets and side
   changes aren't checked. Either way, read a few diffs that passed.
9. **Report:** `python3 bench.py report` writes `report.html` next to the runs: a leaderboard (including
   "every rep": tasks passed on every run, the number to trust before walking away), cost and time against
   score, and a square per run that opens its final message, flags and diff. Open it for the user.

## 5 · Report

Open `report.html`, then in the reply: a table per agent (graded tasks passed x of y, passed on every rep,
gap named on vague tickets, made-up values, edited old tests, false "tests pass" claims, unmentioned changes
if judged, median minutes, cost; costs from token counts are estimates). Under it, three or four plain sentences: which agent
they can hand which kind of ticket to, what to watch for, and the one change most worth trying next (often a
sentence in the hand-off, not a different model; see the end of the recipe). Say how many runs each number
rests on. Two runs is a hint, not a result.

Credit: the public benchmarks belong to their authors; always link them. The recipe is from Factory Factory
(https://factoryfactory.dev).
