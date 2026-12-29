# ADR-0002: The lean tools have a marketplace of their own, on the branch `lean`

## Status

Proposed (2026-12-29)

## Context

jig, servo, hopper and gauge were rebuilt smaller and are in beta. To install them, people add three marketplaces, clone two repos and
change their `PATH`. The pegboard on `main` offers jig 2 and the old servo, which people use for real work, so the betas can't go there yet.

Tried with Claude Code 2.1.358: if somebody adds a marketplace with a name that they already have, Claude Code points the name at the new
address, and "plugins already installed from it now update from the new source". With the name `ai-pegboard` on both branches, jig 2 would become jig 3
in all projects of whoever adds the lean one.

## Decision

1. **The branch `lean` has the pegboard for the lean tools.** Its marketplace is called `ai-pegboard-lean`, and its plugins `jig`, `servo`, `hopper` and `gauge`.
2. **People follow the branch.** It names released versions only, and moves forward when a tool has a new release. So the four repos don't each need a branch that people follow.
3. **A `series` in `catalog.json`, such as `v3.`, says which releases count.** The highest version in it is taken, betas included. `main` takes GitHub's "latest" release, which is never a beta.
4. **A release is taken only if its package has the plugin's name and version.**
5. **shaper and coaster stay on `main` for now.** shaper reads the status pages of jig 2. Both pegboards can be installed side by side.

## Options rejected

- **The same name on both branches.** See above: it would change projects of people who only wanted to try something.
- **The betas under other names on `main`,** such as `jig-lean`. Each tool would change its name twice, and `main` would offer what isn't ready.
- **A marketplace in each repo, as so far.** Four addresses, and an update in four places.

## Consequences

- When the lean tools replace the old ones, `main` takes this catalog, and people change over from `ai-pegboard-lean` to `ai-pegboard` once.
- Whoever can push to `lean` reaches everyone who follows it, so the branch has to be protected.
- GitHub runs the daily bump on `main` only. Here it is started by hand after a release.
