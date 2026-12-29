# ADR-0002: The betas have a pegboard of their own, on the branch `beta`

## Status

Accepted (2026-12-29). The owner: "I think what I want is a "beta" branch on jig/servo/etc. And a beta branch on pegboard that points to those, and people can just install all the betas for the complete harness from there. and once in a while, I make proper releases and update the main pegboard"

## Context

jig, servo, hopper and gauge were rebuilt smaller and are in beta. To install them, people had to add a marketplace for each. The pegboard on `main` offers jig 2 and the old servo, which people use for real work, so the betas can't go there yet.

Tried with Claude Code 2.1.358:

- If somebody adds a marketplace with a name that they already have, Claude Code points the name at the new address, and "plugins already installed from it now update from the new source". With the name `ai-pegboard` on
  both branches, jig 2 would become jig 3 in all projects of whoever adds the beta one.
- If a marketplace names a branch and no commit, and the branch moves to a package with a new version, `claude plugin marketplace update` and `claude plugin update` bring that version.

## Decision

1. **Each tool's repo has a branch `beta`.** It moves only from release to release, so it always holds the newest beta.
2. **The branch `beta` here offers these four branches.** Its marketplace is called `ai-pegboard-beta`. It names no versions and no commits (`"pin": false`), so a new beta needs no change here.
3. **`main` offers proper releases,** pinned to a commit as in [ADR-0001](adr-0001-hub-marketplace-shape.md). It changes when the owner makes one.
4. **shaper and coaster are on `main` only,** as they have no beta. Both pegboards can be installed side by side.

## Options rejected

- **The same name on both branches.** See above: it would change projects of people who only wanted to try something.
- **Pinned versions on `beta`,** with a script to renew them after each release. One more step for each beta, for people who asked for the newest one.
- **A marketplace in each repo, as so far.** Four addresses, and an update in four places.

## Consequences

- Whoever can push to a branch `beta`, here or in a tool's repo, reaches everyone who follows it. So these branches have to be protected.
- A package has to get a new version with each beta. Without one, people keep the old one.
- The files that differ from `main` are the catalog, what is made from it, the README and this decision. This branch is never merged into `main`. For a proper release, the catalog of `main` is changed.
- For the proper releases, people change over from `ai-pegboard-beta` to `ai-pegboard`, or stay with the betas.
