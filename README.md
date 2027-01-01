![AI Pegboard: tools for the AI-native software lifecycle](ai-pegboard.png)

# The pegboard, beta

Four small tools for building software with AI, from one place. **These are the newest betas.** The [pegboard on `main`](https://github.com/ramboz/ai-pegboard) has the proper releases, which for now are the older tools.

<!-- plugins:start -->
| Plugin | What it does | Release | Claude Code | Codex | Copilot CLI |
|---|---|---|:-:|:-:|:-:|
| [jig](https://github.com/ramboz/jig) | Guides an AI session: the working rules, your decisions and the work that is ready, and four short skills to plan, build, fix and decide. | `beta` | ✓ | ✓ | ✓ |
| [servo](https://github.com/ramboz/servo) | Judges a pull request by the rules on your main branch: check your work before you push, or have a fresh agent review the pull request. | `beta` | ✓ | — | ✓ |
| [hopper](https://github.com/ramboz/hopper) | Has the slices you approved built while you are away, and leaves you pull requests that were checked and reviewed. | `beta` | ✓ | — | ✓ |
| [gauge](https://github.com/ramboz/gauge) | Tells you what was built, what waits for you, what is stuck and what it cost. It only reads. | `beta` | ✓ | ✓ | ✓ |
<!-- plugins:end -->

Use jig alone, or all four: jig guides, servo judges, hopper runs the workers, gauge reports.

A **slice** is a small change, planned in a file: what it has to do, as numbered points, and a test for them. A **worker** is Claude Code, started by hopper to build one slice in a copy of your project.

## Install

In your project's folder, with [Claude Code](https://code.claude.com/docs):

```sh
claude plugin marketplace add ramboz/ai-pegboard#beta
claude plugin install jig@ai-pegboard-beta --scope local
claude plugin install servo@ai-pegboard-beta --scope local
claude plugin install hopper@ai-pegboard-beta --scope local
claude plugin install gauge@ai-pegboard-beta --scope local
```

Then start a new session. `--scope local` installs for you in this project only. Take only the lines that you want; hopper needs jig and servo.

**You need** Python 3.9 or later. For servo also a project on GitHub, git 2.41 or later (`git --version`), and [`gh`](https://cli.github.com), logged in with `gh auth login`; its review needs a Mac. For hopper all of that, a Mac, and Claude Code 2.1.326 or later (`claude --version`).

**For hopper, one more line,** so that your terminal knows the command. It takes the newest installed version, and keeps the Mac awake while hopper works:

```sh
echo 'hopper() { caffeinate -i "$(ls -t ~/.claude/plugins/cache/ai-pegboard-beta/hopper/*/bin/hopper | head -1)" "$@"; }' >> ~/.zshrc
```

Open a new terminal. `hopper --version` prints the version.

**Do you have an older jig, servo, hopper or gauge?** Then do [Change over](#change-over) before these lines. Two of the same tool get in each other's way.

### On GitHub Copilot CLI

All four can be installed there. A plugin is then on in all your projects:

```sh
copilot plugin marketplace add ramboz/ai-pegboard#beta
copilot plugin install jig@ai-pegboard-beta
copilot plugin install servo@ai-pegboard-beta
copilot plugin install hopper@ai-pegboard-beta
copilot plugin install gauge@ai-pegboard-beta
```

- **servo's review and hopper's workers still run with Claude Code,** and use your Claude plan. servo's check doesn't need it.
- **For hopper, install jig and servo in Claude Code too,** with the lines further up, as hopper looks for them there. Only Claude Code has the skill `/hopper:setup`, and the line for your terminal is for that installation.
- **It was tried only a little.** jig and gauge worked in a [small trial](https://github.com/ramboz/jig/blob/v3-lean/docs/lean/status.md#what-was-shown). Of servo and hopper, only the check, the start of a review and `hopper status` were tried there.

### On Codex

jig and gauge can be installed there. Nobody has tried them in a real session yet:

```sh
codex plugin marketplace add ramboz/ai-pegboard --ref beta
codex plugin add jig@ai-pegboard-beta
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

More is in the guides of [hopper](https://github.com/ramboz/hopper/tree/beta#readme) and [servo](https://github.com/ramboz/servo/blob/beta/check/README.md).

## Good to know

- **jig is advice.** An agent can ignore it. servo's check on GitHub is what counts, and only with a branch rule. On a free plan, GitHub has those for public repos only.
- **It is as good as your tests.** What neither they nor the review notices gets through.
- **The commands in `servo.json` and `hopper.json` run as you.** The worker itself runs in Claude Code's sandbox, without your logins and without internet. That is not a separate machine.
- **In a public repo, all that hopper pushes is public:** plans, drafts and reasons.
- **It is not shown that these tools make real work better.** In tests with small tasks, jig kept agents from breaking recorded decisions. [What was tried](https://github.com/ramboz/jig/blob/beta/docs/lean/status.md) has the numbers.

## Update

```sh
claude plugin marketplace update ai-pegboard-beta
claude plugin update jig@ai-pegboard-beta --scope local
```

The second line once for each plugin and project. servo's check on GitHub doesn't change with it: `.github/workflows/servo.yml` in your project names it by a commit.

## Change over

Do this before the lines under [Install](#install). `claude plugin list` shows what you have, and for each plugin its `Scope`.

**From the first lean betas** (`jig-lean`, and hopper, servo or gauge from an address of their own): uninstall them. Leave out what you don't have.

```sh
claude plugin uninstall jig-lean@jig-lean --scope local
claude plugin uninstall hopper@hopper --scope local
claude plugin uninstall servo@servo --scope local
claude plugin uninstall gauge@gauge --scope local
```

The list says `Scope: user` for one of them? Then it is installed for all your projects. Put `--scope user` in place of `--scope local` for that one, which takes it out of all of them, once. With `Scope: local`, repeat its line in each project that has it.

After the last project: `claude plugin marketplace remove jig-lean`, and the same for `hopper`, `servo` and `gauge`. Keep `servo` if you still use servo 0.x somewhere, as it comes from a marketplace of the same name. If you made the folder `~/lean`, delete it and the line with `lean/servo` in `~/.zshrc`.

**From jig 2, or an older servo:** turn it off in the projects where you try the new one. It stays on everywhere else. Use the name that `claude plugin list` shows, for example:

```sh
claude plugin disable jig@ai-pegboard --scope local
```

There is no way yet to move a project's jig 2 files over, so take a project that doesn't have them.

## Remove

```sh
claude plugin uninstall jig@ai-pegboard-beta --scope local
```

The same for the others. After the last project: `claude plugin marketplace remove ai-pegboard-beta`, and delete the line `hopper()` in `~/.zshrc`. What the tools wrote in your project are plain files. For servo and hopper, delete the branch rule `servo` on GitHub first if you set one (Settings, Rules, Rulesets), then `servo.json`,
`hopper.json` and `.github/workflows/servo.yml`.

## Tell us

What went wrong or was hard to follow, also if you gave up: [open an issue](https://github.com/ramboz/ai-pegboard/issues). Issues are public, so leave out code and names that aren't.

## For whoever releases this

- **A beta:** release it in the tool's repo, then move that repo's branch `beta` to the release. Nothing changes here: this pegboard names the four branches, and no versions.
- **A proper release:** publish it in the tool's repo as a full release, not a prerelease. The pegboard on `main` finds it every day and opens a pull request for it. The first time, take the tool's entry from here into the catalog of `main` before that, without `pin` and `ref`: the new tools are in other folders than the old ones.

`catalog.json` is the only file to edit, for a new tool or another text. Then run `python3 scripts/build_marketplaces.py`. [ADR-0002](docs/decisions/adr-0002-a-pegboard-for-the-betas.md) says why there are two pegboards.
