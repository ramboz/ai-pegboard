![AI Pegboard: tools for the AI-native software lifecycle](ai-pegboard.png)

# The lean pegboard

> **In preparation.** jig `v3.0.0-beta.18` still has to be released. Until then this branch names an unreleased version of jig. Please don't pass it on yet.

Four small tools for building software with AI, from one place. **They are betas.** The [pegboard on `main`](https://github.com/ramboz/ai-pegboard) has the older tools, and stays as it is.

<!-- plugins:start -->
| Plugin | What it does | Release | Claude Code | Codex | Copilot CLI |
|---|---|---|:-:|:-:|:-:|
| [jig](https://github.com/ramboz/jig) | Guides an AI session: the working rules, your decisions and the work that is ready, and four short skills to plan, build, fix and decide. | `v3-lean` | ✓ | ✓ | ✓ |
| [servo](https://github.com/ramboz/servo) | Judges a pull request by the rules on your main branch: check your work before you push, or have a fresh agent review the pull request. | `v1.0.0-beta.8` | ✓ | — | — |
| [hopper](https://github.com/ramboz/hopper) | Has the slices you approved built while you are away, and leaves you pull requests that were checked and reviewed. | `v0.2.0-beta.3` | ✓ | — | — |
| [gauge](https://github.com/ramboz/gauge) | Tells you what was built, what waits for you, what is stuck and what it cost. It only reads. | `v1.0.0-beta.6` | ✓ | ✓ | ✓ |
<!-- plugins:end -->

Use jig alone, or all four: jig guides, servo judges, hopper runs the workers, gauge reports.

A **slice** is a small change, planned in a file: what it has to do, as numbered points, and a test for them. A **worker** is Claude Code, started by hopper to build one slice in a copy of your project.

## Install

In your project's folder, with [Claude Code](https://code.claude.com/docs):

```sh
claude plugin marketplace add ramboz/ai-pegboard#lean
claude plugin install jig@ai-pegboard-lean --scope local
claude plugin install servo@ai-pegboard-lean --scope local
claude plugin install hopper@ai-pegboard-lean --scope local
claude plugin install gauge@ai-pegboard-lean --scope local
```

Then start a new session. `--scope local` installs for you in this project only. Take only the lines that you want; hopper needs jig and servo.

**You need** Python 3.9 or later. For servo also a project on GitHub, git 2.41 or later (`git --version`), and [`gh`](https://cli.github.com) with your login; its review needs a Mac. For hopper all of that, a Mac, and Claude Code 2.1.326 or later (`claude --version`).

**For hopper, one more line,** so that your terminal knows the command. It takes the newest installed version, and keeps the Mac awake while hopper works:

```sh
echo 'hopper() { caffeinate -i "$(ls -t ~/.claude/plugins/cache/ai-pegboard-lean/hopper/*/bin/hopper | head -1)" "$@"; }' >> ~/.zshrc
```

Open a new terminal. `hopper --version` prints the version.

**Do you have an older jig, servo or hopper?** Then read [Change over](#change-over) first. Two of the same tool get in each other's way.

jig and gauge can be installed in Codex and GitHub Copilot CLI too, but nobody has used them there for real work yet:

```sh
codex plugin marketplace add ramboz/ai-pegboard --ref lean
codex plugin add jig@ai-pegboard-lean

copilot plugin marketplace add ramboz/ai-pegboard#lean
copilot plugin install jig@ai-pegboard-lean
```

## Try jig in five minutes

Say to Claude: "We keep all amounts in whole cents. Write that down." It writes that to a file, on a branch of its own. Stay on that branch, start a new session, and ask for amounts as decimals. It should stop and ask. Merge the branch if you want to keep the decision.

Until your project has a decision or a spec, jig says nothing at the start of a session. That is meant so.

## Have something built while you are away

Allow an hour for the first time. Take a public project on GitHub where a mistake does no harm, with tests that run with one command and need no database, Docker, login or internet.
They should not start a server or a browser either: a worker can't do that without [a setting that opens more](https://github.com/ramboz/hopper#tests-that-start-a-server). It can't add packages, so add what a slice needs yourself first.

1. **Set the project up.** Type `/hopper:setup`. It looks whether the project fits, writes `servo.json`, `hopper.json` and a workflow, and tries them for free. Read them: the first two have the cost limits. Merge its pull request.
   Its check is red this once, as main has no rules yet. It also offers branch rules. With them, only a pull request with both checks green gets into main, and **nobody can push to main any more, you included**. For a first try you can say no.
2. **Plan something small.** `git checkout main && git pull`, then in a new session: "Plan this with the spec skill: … Two slices at most." You get numbered points and a test for each. **This is where your attention counts,** as the worker is held to these and to nothing else.
   A slice that you want built has to be `ready`. Say "push it and open a pull request", and merge that. **Merging is your approval to build it.**
3. **Let it build.** In a terminal, in the project's folder: `hopper status` shows what comes next and what is missing, for free. Then `hopper run` builds one slice, and `hopper run --all` one after the other. Leave the lid open and go away.
   Don't start a long run from a Claude session: Claude Code stops a command after a while.
   **What it costs:** with the limits that the setup writes, at most $13 for one slice and $10 a day for this project on this computer. A slice of our demo cost $0.26 to $1.64. With a Claude plan that is an estimate of use, not a bill. Your own sessions for the setup and the plan come on top.
4. **Look at the pull request and merge it,** or close it. Programs have checked and reviewed it, and no person. "What did hopper build?" gives you a report with the costs.

| In a Claude session | What happens | Cost |
|---|---|---|
| `/servo:check` | runs the project's checks on your work before you push | what your tests cost, so usually nothing |
| `/servo:review 12` | a fresh agent reviews pull request 12 and writes its result there | up to twice `max_usd` in `servo.json` |
| "What did hopper build?" | gauge's report: what was built, what waits for you, what is stuck, and what it cost | free |

| In a terminal | What happens | Cost |
|---|---|---|
| `hopper status` | shows what is next, stuck or waiting for you, and what was spent today | free |
| `hopper run`, `hopper run --all` | builds, or goes on where it was. Ctrl-C is safe | up to the limits above |

### If it stops

| You see | What to do |
|---|---|
| `not set up` | The pull request of step 1 isn't merged yet |
| `waits: …` | GitHub, the review or the day's limit holds it up. Run `hopper run` again later |
| `not started: …` | It waits for another slice, or its file names no test. Correct that with a plan |
| `… is not one of the owners`, or `may not push` | Another GitHub login is active: `gh auth switch` |
| `stuck` | All tries have failed. The reasons are in the pull request. Often the plan is what is wrong: too much in one slice, or no word on where it ends. Correct the plan and merge that, close the pull request, and delete its branch `hopper/…`. The next run starts afresh |
| `stopped at a decision` | The slice goes against a decision of yours. The pull request proposes a new one. If you agree, press "Ready for review", merge it, tell Claude "I accept that decision", and merge what it makes of that. If not, close it and change the slice. Delete the branch in both cases |
| The review is wrong | Comment `servo: accept` and your reason, in one line, on the pull request. Then `/servo:review` with its number. If it is still a draft, press "Ready for review" before you merge |

More is in the guides of [hopper](https://github.com/ramboz/hopper#readme) and [servo](https://github.com/ramboz/servo/blob/v1-lean/check/README.md).

## Good to know

- **jig is advice.** An agent can ignore it. servo's check on GitHub is what counts, and only with a branch rule. On a free plan, GitHub has those for public repos only.
- **It is as good as your tests.** What neither they nor the review notices gets through.
- **The commands in `servo.json` and `hopper.json` run as you.** The worker itself runs in Claude Code's sandbox, without your logins and without internet. That is not a separate machine.
- **In a public repo, all that hopper pushes is public:** plans, drafts and reasons.
- **It is not shown that these tools make real work better.** In tests with small tasks, jig kept agents from breaking recorded decisions. [What was tried](https://github.com/ramboz/jig/blob/v3-lean/docs/lean/status.md) has the numbers.

## Update

```sh
claude plugin marketplace update ai-pegboard-lean
claude plugin update jig@ai-pegboard-lean --scope local
```

The second line once for each plugin and project. servo's check on GitHub doesn't change with it: `.github/workflows/servo.yml` in your project names it by a commit.

## Change over

Do this in each project, after the lines under [Install](#install). `claude plugin list` shows what you have.

**From the first lean betas** (`jig-lean`, and hopper or servo from an address of their own):

```sh
claude plugin uninstall jig-lean@jig-lean --scope local
claude plugin uninstall hopper@hopper --scope local
claude plugin uninstall servo@servo --scope local
```

Leave out what you don't have. After the last project: `claude plugin marketplace remove jig-lean`, and the same for `hopper` and `servo`. If you made the folder `~/lean`, delete it and the line with `lean/servo` in `~/.zshrc`.

**From jig 2, or an older servo:** turn it off in the projects where you try the lean one. It stays on everywhere else. Use the name that `claude plugin list` shows, for example:

```sh
claude plugin disable jig@ai-pegboard --scope local
```

There is no way yet to move a project's jig 2 files over, so take a project that doesn't have them.

## Remove

```sh
claude plugin uninstall jig@ai-pegboard-lean --scope local
```

The same for the others. After the last project: `claude plugin marketplace remove ai-pegboard-lean`, and delete the line `hopper()` in `~/.zshrc`. What the tools wrote in your project are plain files. For servo and hopper, delete the branch rule `servo` on GitHub first if you set one (Settings, Rules, Rulesets), then `servo.json`,
`hopper.json` and `.github/workflows/servo.yml`.

## Tell us

What went wrong or was hard to follow, also if you gave up: [open an issue](https://github.com/ramboz/ai-pegboard/issues). Issues are public, so leave out code and names that aren't.

## For whoever releases this

`catalog.json` is the only file to edit. After a release of one of the tools:

```sh
python3 scripts/bump_catalog.py && python3 scripts/build_marketplaces.py
```

It takes the newest release of each tool's `series`, betas included, and refuses one whose package has another name or version. [ADR-0002](docs/decisions/adr-0002-a-lean-pegboard-on-its-own-branch.md) says why there are two pegboards.
