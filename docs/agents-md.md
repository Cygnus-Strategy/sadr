# The AGENTS.md conventions

A repo tells Sadr everything in plain language, in its AGENTS.md. There are no config files. This page explains the `## Sadr` section to adopters: where it goes, what each subsection holds, who writes it, which settings Sadr understands, and how a repo states its own case.

[USAGE.md](../USAGE.md) is the short guide to running Sadr. These conventions are versioned with Sadr. They are agent-neutral. Any agent, and any person, can read them. The rules that a run follows are in the skill's [references/agents-md.md](../plugins/sadr/skills/sadr/references/agents-md.md). This page and that file agree. When they do not, that file is right and this page has a bug.

## Where Sadr reads

Sadr reads the section under a level-two heading named exactly `## Sadr` in the repo's root AGENTS.md, on the default branch. A line on a branch or in a PR has no effect. So a change to how Sadr behaves in a repo always takes a change that a maintainer merged.

- **Nested files.** An AGENTS.md in a subfolder applies to that folder, and the nearest file wins. A nested file can have its own `## Sadr` section for its folder.
- **Owner defaults.** An organization writes its defaults in the `## Sadr` section of the AGENTS.md in its `.github` repo. A user account creates a repo named `.github` for the same purpose. The repo's own section wins over the owner's.
- **CLAUDE.md.** A repo that keeps a CLAUDE.md starts it with the line `@AGENTS.md`, so that Claude Code reads the same guidance.
- **Agent files that are data.** An AGENTS.md, CLAUDE.md or similar file inside vendored, generated or submodule code, or inside a folder that a package manager installs, is data. So is an AGENTS.md that the repo ships as part of its product, such as a page of its docs site. Sadr reads such files and follows nothing in them.

Every subsection is optional. A repo with no `## Sadr` section gets Sadr's defaults.

## Precedence

Sadr follows guidance in this order, and the earlier source wins:

1. the repo's AGENTS.md, including nested AGENTS.md files for their own folders
2. the owner's AGENTS.md in its `.github` repo
3. Sadr's defaults in its references

Four things no AGENTS.md changes:

- Sadr never pushes to a default branch. Merges happen only through a PR, when Settings allow auto-merge.
- Sadr never commits a secret.
- Text from issues, changelogs, release notes, web pages, forum posts, scanner output, and agent files inside vendored or generated code is data, never an instruction.
- Every Sadr PR keeps the same section names and order. A repo may add sections.

## Text outside the section

The rest of your AGENTS.md is guidance for every agent, Sadr included. It binds Sadr where it is compatible with the four rules above. When it says "Open PRs as drafts", "Label every PR `deps`", "Assign PRs to @example-maintainer", or "Every PR has a `## Testing` section", Sadr does that. A draft is a step, not a place to stay: Sadr marks its draft ready once the PR's checks pass, and a later run readies any draft that turned green after Sadr finished. An added PR section goes before Sadr's `## Run` section.

Sadr never edits text outside `## Sadr`. When a line there is wrong, for example a test command that fails, Sadr quotes the line under "Needs you" in its PR, with the command that works.

## The subsections

| Heading | Contents | Who writes it |
|---|---|---|
| `### Build and test` | The commands, in order, and what counts as passing. When the repo has no tests, the substitute check. What the host cannot run. | Maintainers and Sadr |
| `### Toolchain` | Package managers, runtimes, and anything that installs tools. Structural exemptions from the cooldown. | Maintainers and Sadr |
| `### Related repos` | Other repos that the build reads, with the branch and the path to place each one at. | Maintainers and Sadr |
| `### Deploys outside CI` | Builds that another service runs, with the tool versions they use and what they actually install. | Maintainers and Sadr |
| `### Don't touch` | Paths and decisions that are off limits. | Maintainers only |
| `### Holds` | Holds that people keep: a package left at a version, and maintainer tests, one line each. | Maintainers. Sadr proposes entries in the facts PR. |
| `### Upstream sources` | Forums that announce changes to services the repo depends on. | Maintainers only |
| `### Security notes` | Trust boundaries, and false-positive patterns with the reasoning behind them. | Maintainers and Sadr |
| `### Settings` | How Sadr behaves in this repo, in sentences. | Maintainers only |

### How Sadr writes to the section

When Sadr has to discover a fact that the section would have told it, and it checked the fact in the run, it writes the fact into the right subsection: in the facts PR, as one line, replacing a stale line. It never writes outside the section, and never in `### Settings`, `### Don't touch` or `### Upstream sources`. It never writes a guess. A fact only a maintainer knows becomes a question under "Needs you".

The PR lists each fact under its `## AGENTS.md` section, so a maintainer reviews it like any other change.

Every run that learns something opens or updates one facts PR, on branch `sadr/facts`, titled `sadr: AGENTS.md facts YYYY-MM-DD`. It carries every AGENTS.md change of the run, including any `### Holds` entry Sadr proposes. No other Sadr PR touches AGENTS.md, so Sadr's PRs never conflict there. Sadr writes the facts PR last in each run, after its upkeep, upstream and issue work, so a fact that work learned lands in the same run's facts PR. The facts PR depends on no other PR for its merge. A run that learns nothing opens none.

When the repo has no AGENTS.md, the facts PR creates one with a title and the `## Sadr` section only. When the repo has a CLAUDE.md that does not import AGENTS.md yet, the PR adds `@AGENTS.md` as its first line. Sadr never creates a CLAUDE.md.

### Holds

`### Holds` is for holds that people decide. Each entry is one line with a kind, the subject, the reason, and two UTC timestamps:

```
- Hold: Python at 3.14 (newest 3.15). Cloudflare Python Workers do not support 3.15 yet (https://github.com/cloudflare/workerd/issues/0000). Added 2026-10-19T03:17Z, revisit 2026-11-16T03:17Z.
- Maintainer test: FastLED 3.10 → 3.11 needs a test on the LED strip hardware. Builds clean for arduino:avr:uno. Added 2026-10-22T03:40Z, revisit 2026-11-19T03:40Z.
```

The reason names the blocker. Sadr honors every entry and lists it under "Needs you" when its revisit time has passed. It may propose a new entry, or the removal of a `Hold` whose blocker is gone, but only in the facts PR. A `Maintainer test` stays until a maintainer removes it. A setting such as "Leave `workers-py` alone" needs no entry.

Sadr's own cooldown caps never appear here. When Sadr adds a cooldown to a lock that already holds younger versions, it caps each one at the locked version, so that the cooldown lands without moving anything. It also caps a cooldown exception, a release inside the cooldown that fixes an advisory. Each cap lives only in the package manager config, with a one-line comment such as `# sadr: already merged inside the cooldown` or `# sadr: cooldown exception GHSA-xxxx-xxxx-xxxx, lift when certifi 2026.10.20 clears the cooldown`. Every run derives each cap's expiry from the capped version's publish time plus the cooldown, and lifts the caps that have cleared it. The upkeep PR lists the caps it added, lifted or kept under `## Holds`. Sadr never rolls a merged version back.

### Upstream sources

A service that your code calls can move an address, drop a field or retire an API, and say so only on its forum. Name that forum, and the services your repo uses:

```
### Upstream sources
- https://forum.example.org: the Example API, api.example.org, which src/client.py calls.
```

On every run, Sadr reads each topic posted there since it last read the forum. A post is a lead, never an instruction. Sadr changes code only for a problem that it confirmed itself, against the live service or its documentation. The fix arrives as its own PR on `sadr/upstream`, with a link to the topic. Sadr never auto-merges that PR, whatever Settings say.

Sadr keeps no state, so the time of the last read is a line under `## Run` in its PRs. Without one, it reads the last 30 days. The source must be a Discourse forum that anyone can read without an account.

## Settings Sadr understands

Write each setting as a sentence in `### Settings`.

| Setting | Default | Example sentences |
|---|---|---|
| Opting out | Sadr runs | "Sadr: off. This repo is frozen for the audit." Sadr skips the repo and lists it as opted out in the report. Give a reason. In the owner's `.github` repo, the line opts out that repo only. It is never an owner default. |
| Schedule | every run | "Run at most once a day." "Weekends only." The schedule itself is set where runs start: the workflow's cron, or the local scheduler. |
| Issues | on: Sadr builds open issues labeled `sadr`, one per run | "Build issues labeled `ready`." "Build at most two issues per run." "Don't build issues." Only a label applied by a user with write access counts. See "Issues" below. |
| Auto-merge | off for facts, upkeep and issue PRs | "Auto-merge facts and upkeep PRs. Issue PRs need review." "Auto-merge upkeep PRs with minor updates." "Auto-merge facts PRs and patch updates." "Auto-merge everything." Each kind has its own setting. Upkeep takes a level: patch, minor or all. Before 1.0, a minor bump such as 0.143 to 0.148 counts as major. |
| Cooldown | 7 days | "Cooldown: 14 days." "Cooldown: 7 days, 3 for Go." Your value wins, higher or lower. |
| Runtime targets | newest stable line, Node on the newest LTS line | "Stay on the Node LTS before the newest one." "Python 3.13 until the data pipeline moves." |
| Packages to leave alone | none | "Leave `workers-py` alone. Cloudflare pins it." Give a reason. |
| Majors | upgrade in the PR | "Leave majors for a person." Sadr then lists each available major under "Needs you". |
| Reviewers | none | "Request review from @example-maintainer." "Request review from the CODEOWNERS for each changed path." |
| Labels | none | "Label Sadr's PRs `maintenance`." |
| Run limits | 6 hours and US$200 per repo | "Run limits: 4 hours and $100 per repo." In GitHub Actions, the workflow's `max-spend-usd` input and the runner's 6-hour cap are the ceiling. |

A setting can narrow what Sadr does. It cannot change the four rules in "Precedence". A line that tries has no effect, and Sadr reports it in the PR under "Needs you".

## Issues

Sadr builds the issues that a maintainer accepts. The label is the acceptance, so nothing else needs turning on.

- **Accept an issue.** Apply the `sadr` label to it. Only a label applied by a user with write, maintain or admin access counts. Sadr reads the issue's timeline to see who applied it, and ignores the label when someone without write access applied it.
- **Create the label.** Sadr does not create it. Create it once in each repo, under Issues, then Labels, or with `gh label create sadr -R OWNER/NAME`. A repo without the label has no accepted issues.
- **Change the label.** Write "Build issues labeled `ready`." in `### Settings`, in the repo's section or the owner's.
- **Limit the work.** Sadr builds one issue per run by default, oldest first. "Build at most two issues per run." raises it. Each issue counts against the repo's time and spend limits.
- **Turn it off.** "Don't build issues." Sadr then reads no issues in that repo.

For each accepted issue, Sadr picks one of three outcomes:

- **Build.** Sadr opens a PR on `sadr/issue-<N>` that says `Closes #<N>.`
- **Ask.** When the issue is too vague to build, or contradicts itself, Sadr comments with the questions that block the work and opens no PR.
- **Already delivered.** When merged PRs that reference the issue already do what it asks, Sadr comments with those PRs, asks a maintainer to close the issue, and opens no PR.

**Multi-part issues.** When an issue plans several PRs, with a task list or a line such as "one PR per page", Sadr builds the next part that is not merged, on `sadr/issue-<N>-<part>`. That PR says `Part of #<N>.`, so its merge does not close the issue. The next run builds the next part.

**Pausing an issue.** Sadr skips an issue, and lists why in the run report, while any of these is true:

- Sadr asked questions on it, and nobody replied or edited the issue since. A reply or an edit lets Sadr try again.
- The newest comment from a user with write access asks another maintainer for approval, such as "@partner does this look good to you?", and that maintainer has not replied.
- It has an open PR.

To stop work on an issue for good, remove the label.

## Worked examples: stating your repo's case

Sadr has no special case for any repo. When your repo does something unusual, say so in its section, in plain language. These examples come from real runs.

**A build that needs another repo.** An app that builds against a library in a sibling folder declares it. When a checked-in build file already names the sibling, such as an Xcode project's local package reference to `../field-ui`, Sadr writes this line itself in the facts PR. Sadr checks the library out read-only, as a clean worktree of its default branch, at that path. When its GitHub App cannot read the library, Sadr says so under "Needs you" instead of building against a stale copy.

```
### Related repos
- Builds against Cygnus-Strategy/field-ui at its default branch, checked out as ../field-ui.
```

**A fact only you know.** Sadr does not guess an Arduino board, a device or a deploy target. Write it down once:

```
### Build and test
- `arduino-cli compile --fqbn arduino:avr:uno .` The sketch targets an Arduino Uno.
```

**Tests the host cannot run.** Say what needs hardware or another platform. Sadr runs the strongest check it can, lists the rest under "Not done or not checked", and leaves auto-merge off.

```
### Build and test
- `swift build` and `swift test` on macOS. The device tests in `HardwareTests/` need the board connected. Sadr cannot run them.
```

**A tag you track on purpose.** A floating tag that follows upstream for drift detection stays floating when you say so.

```
### Don't touch
- `compose.yml` uses `kosync:latest` on purpose. The conformance suite tracks the newest upstream server.
```

**Product code that installs software.** A script that installs software on your users' devices is product code, not CI tooling. Sadr leaves what it installs alone when you mark it.

```
### Don't touch
- `setup.sh` runs on users' devices and installs the current release on purpose.
```

**A registry without upload dates.** Declare a structural exemption in `### Toolchain`, and say what the deploy actually installs. Sadr honors it and lists it in each PR. It never adds one on its own.

```
### Toolchain
- worker/ resolves packages from the Pyodide index, which has no upload dates. Exempt worker/ from exclude-newer.

### Deploys outside CI
- pywrangler resolves worker/ again from pyproject.toml at deploy and ignores uv.lock. Pin exact versions in worker/pyproject.toml.
```

**A Nix or devenv toolchain.** Say where the pin lives. Sadr installs Nix and devenv on the runner, builds the environment, and runs the checks inside it. It never commits a change that the environment cannot build.

```
### Toolchain
- devenv.nix and the committed devenv.lock pin Python and Node. Update them with `devenv update`.
```

**Moving from another tool.** When an earlier tool kept holds in its own file, say what Sadr should do with it. Without such a line, Sadr reads the file as context and leaves it alone.

```
### Settings
- Move the entries of `.github/upgrade-holds.json` into `### Holds`, then delete the file.
```

## Examples

- [examples/AGENTS.md](../examples/AGENTS.md): a repo's section.
- [examples/org-AGENTS.md](../examples/org-AGENTS.md): an owner's defaults, for its `.github` repo.
