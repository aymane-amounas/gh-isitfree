# gh-isitfree

Find out whether a GitHub issue is really free before you spend an evening on it.

"Open" and "unassigned" do not mean free. Someone may already have a pull request up, the bug may be fixed on `main`, or the reporter may be waiting to send their own patch.

```console
$ gh isitfree stablyai/orca#96912
TAKEN #96912 [Bug]: Run lists show a precheck that timed out or never ran the same as "nothing to do"
      - open pull request: https://github.com/stablyai/orca/pull/96915
      - the reporter offers to send the fix

$ gh isitfree pydantic/monty#1546
CHECK #1546 Float sum differs from CPython compensated summation
      - Manoj7ar says it looks fixed
```

Output from 30 December 2026. Issues change, so yours may differ.

## Install

Needs the [GitHub CLI](https://cli.github.com/), signed in, and Python 3.9 or newer. No other dependencies.

```bash
gh extension install aymane-amounas/gh-isitfree
```

## Use

```bash
gh isitfree OWNER/REPO#NUMBER
```

Give it `OWNER/REPO` alone to check the 30 newest open issues.

| Verdict | Exit code | Meaning |
| --- | --- | --- |
| FREE | 0 | No sign that anyone has it |
| CHECK | 1 | Read the thread first: a claim, an offer, a merged pull request, an open one with a similar title, or "looks fixed" |
| TAKEN | 2 | Closed, assigned, or an open pull request mentions it |

Errors exit with 3. When checking a whole repository, success exits with 0.

## What it cannot tell you

- A pull request that never mentions the issue is only found by a similar title, among the 100 newest open ones.
- A pull request that only mentions the issue in passing still counts.
- Comment matching is a short list of English phrases.
- It reads the last 100 linked events and the last 50 comments.
- It does not know whether the project accepts outside pull requests. Read `CONTRIBUTING.md`.

So FREE means "no sign of anyone", not "guaranteed".

## Privacy

It talks only to GitHub, through your own `gh` login, and stores nothing.

## Contributing

Ideas and questions go in [Discussions](https://github.com/aymane-amounas/gh-isitfree/discussions). See [CONTRIBUTING.md](CONTRIBUTING.md).

MIT licensed.
