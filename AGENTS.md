# quant-alpha-lab

Two goals, the first weighing more: a backtesting platform we can trust, and strategies worth trading. The two books, QT
and HOAIT, feed both.

## Who decides

The user has delegated judgement on chapter records and is reading the books later, at their own pace. Judge entries
yourself and keep moving; bring the user results and decisions, not review work. Commit and push to the working branch and
keep its issues up to date as you go. These stay theirs: merging to `main`, spending money, opening accounts, opening the
2021+ holdout, and real trades.

## Answering the user's questions

Answers must agree with the book, the platform and the results so far. Before answering:

1. Look in `records/` for the chapter, then reopen the book's own section if the record does not settle it.
2. Check the current code and `results/`, not memory, for what the lab does and found.
3. Say which part is the book's view (with chapter and section), which is our evidence, and which is your opinion. Where
   they disagree, say so and which one you trust.

If the user is working through a lesson, let them try before giving its answer.

## Working a ticket

1. Read the ticket and say its title.
2. Build it in slices: one failing test, the code that passes it, then the next (the `tdd` skill). Codex may build.
3. Run the full tests.
4. Review the diff against the ticket and the project's rules (the `code-review` skill), then fix what is confirmed.
5. Commit and push. When GitHub's run of the tests has passed, close the ticket with a comment.

The ticket is done when that comment shows the failing line of each test, every review finding with what became of it, and
every result that moved. A skipped step is named there with its reason, and the user is told.

## Recording resources

Record every outside resource you meet, in a book or elsewhere: a site, tool, dataset, paper or book. Record it even if we will
not use it, and say why not. Check its own pages first. It goes in the record of the chapter that names it, as an accepted
`Resource`. If no chapter does, use the closest chapter and write in `Source` where it was found. Then run
`python -m alphalab.records`.

## Choosing ideas

Rank by `docs/ranking-ideas.md`, which also says what must happen before a test and before the holdout.

## Agent skills

### Issue tracker

Issues and specs live in GitHub Issues for `7josh7/quant-alpha-lab`, via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default labels: needs-triage, needs-info, ready-for-agent, ready-for-human, wontfix. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
