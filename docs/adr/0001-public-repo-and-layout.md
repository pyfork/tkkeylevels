# ADR 0001: Public repository, tree layout, and the way back to private

Status: accepted 2026-12-10

## Contents

- [Context](#context)
- [Decisions](#decisions)
- [Pivot: going private](#pivot-going-private)
- [Consequences](#consequences)

## Context

Keylevels is built by agents that merge their own routine pull requests. The merge guards (required checks, an environment, a ruleset) need a repository where those features are available. On GitHub's free plan they are available on public repositories only.

[Back to top](#contents)

## Decisions

1. **The repository is public.** Everything pushed is public, so nothing private is ever committed. The owner accepted this because the guards need it on the free plan, and the product's plans and checks are fine to show.
2. **Layout.** `specs/`, `plans/` and `acceptance/` sit at the repository root and are public. `docs/` holds what people read and is private by default. Only `docs/adr/` and `docs/architecture/` are tracked and public.
3. **Public feature briefs follow two rules.**
   - Thin: a brief holds only what a user can see, plus the acceptance points.
   - Just in time: a brief is written only when the feature is about to be built.
4. **The rules repository (option A).** The guard variables point straight at the private rules repository. Its name may show in public Actions logs. Its contents stay private. The goal is to keep the contents private, not the name.
5. **Story ids.** An id such as `a01` may appear in public files. Story paths and titles may not. Public files point by id, never by path.

[Back to top](#contents)

## Pivot: going private

The repository can go private if the owner moves to GitHub Pro. Checklist:

- [ ] Environments are kept on Pro.
- [ ] Code owners are kept on Pro.
- [ ] Protected branches are kept on Pro.
- [ ] Stars and watchers are erased by the change.
- [ ] Forks made while public stay public.
- [ ] Actions becomes metered (minutes are billed past the plan's allowance).
- [ ] Rulesets work on a private repository owned by a personal Pro account: **not checked** (GitHub's documentation is unclear). Check before any pivot.

[Back to top](#contents)

## Consequences

- Anything committed stays in history. Scan every diff, commit message, PR text and branch name against the private-patterns list before pushing.
- Thin, just-in-time briefs keep unbuilt ideas out of public view.
- Going private later costs the items above; the decision is reversible.

[Back to top](#contents)

Builder-Sonnet5.5-agent
