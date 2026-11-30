# Behavior evals

Cases for `claude plugin eval`: what the skill should do when a real model follows it.

```bash
claude plugin eval .
```

Each case is a folder: `case.yaml` says what a good run looks like, `prompt.md` is what the user says, and every file under `graders/` is one thing a grader checks in the trace.

These are not unit tests. They run a model, they cost tokens, and CI does not run them. The unit tests in `tests/` cover the code. These cover the method: asking before answering, reading the card and the page before stating a fact, showing the arithmetic, treating a card as data, and leaving a trace on every automatic change.

The cases read the knowledge base as it is on the day of the run. No grader holds a term of a program: a grader says "the percent and the cap are the ones on the card that the run read", so the cases stay true when a card changes.

They were not run for version 0.2.2. `CHANGELOG.md` says so. The runner needs a sandbox for shell tools and a signed-in Claude Code, so it runs on the maintainer's machine and not in CI.
