---
description: Generate Fair Freecam release notes using the fork and upstream release ranges.
---

Generate a release entry for `CHANGELOG.md` in the exact structure below. Use the latest published Fair Freecam release as the baseline, not necessarily the version on main. Determine the previous and current upstream Freecam bases separately. Compare the actual fork changes, upstream changelog and relevant commits/PRs; do not rely on commit messages alone. If a baseline cannot be established, state the limitation instead of inventing changes.

Write concise, factual Markdown in English. Keep player-facing changes under Main changes and CI, testing, dependency, compatibility implementation and other engineering changes under Technical changes. Deduplicate prerelease notes and do not describe features already present in the previous upstream base as new. Distinguish upstream changes actually inherited by Fair Freecam from changes intentionally excluded for fairness or irrelevant to Fabric-only releases. Preserve upstream attribution and link relevant upstream PRs when available. Do not promise server approval, unverified compatibility or successful runtime testing.

Use the following structure for every release (replace placeholders; never output the angle-bracket placeholders themselves):

```markdown
## <FAIR_FREECAM_VERSION> (<UTC_RELEASE_DATE>)

<SHORT_DESCRIPTION_WITH_NEW_VERSIONING>

### Fair Freecam changes

#### Main changes

<MAIN_CHANGES>

#### Technical changes

<TECH_CHANGES>

### Freecam changes

Upstream range: <OLD_UPSTREAM_VERSION> → <CURRENT_UPSTREAM_VERSION> (link to upstream comparison when available).

#### Main changes

<MAIN_CHANGES_BETWEEN_OLD_UPSTREAM_AND_CURRENT_UPSTREAM>

#### Technical changes

<TECH_CHANGES_BETWEEN_OLD_UPSTREAM_AND_CURRENT_UPSTREAM>
```

The short description should identify the new Fair Freecam version and upstream base, summarize the most important improvements, and explain the calendar versioning format `YY.M.PATCH` (UTC year, month, zero-based monthly patch counter). If upstream did not change, retain both upstream headings and say so. Keep all existing historical entries unchanged. Return only the new release entry for review, without editing files, publishing releases, or changing version numbers unless explicitly requested. The format must remain compatible with Knope and the changelog linter.
