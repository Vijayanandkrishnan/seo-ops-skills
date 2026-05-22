# Simple SOP: Safe SEO Skills Workflow

Use this workflow when you want SEO progress without breaking a live site.

## 1. Install The Skills

Copy both skills into your local skills folder:

```bash
mkdir -p ~/.codex/skills
cp -R skills/seocat ~/.codex/skills/
cp -R skills/safe-seo-operator ~/.codex/skills/
```

## 2. Run `seocat` First

Use `seocat` as the main organizer.

Example request:

```text
Use /seocat to audit and categorize https://example.com
```

`seocat` should produce three main task files:

- `tech_team_tasks.csv`
- `seo_team_tasks.csv`
- `ai_tasks_for_safeseo.csv`

These are the main tracking files. Teams should update status directly in these sheets until completion.

## 3. Review The Three Queues

### Tech Team Tasks

Send to developers/admins only.

Typical items:

- redirects
- noindex/canonical changes
- schema deployment
- sitemap or robots settings
- performance fixes
- theme, plugin, code, server, cache, CDN, navigation, or form changes

### SEO Team Tasks

Send to the SEO lead/team.

Typical items:

- keyword/page intent
- metadata approval
- H1 and content recommendations
- sitemap/GSC decisions
- page keep/remove/merge decisions
- owner review items

### AI Tasks For SafeSEO

Use this file as the input for `safe-seo-operator`.

Only approved Green tasks should be run live.

Typical allowed items:

- SEO titles
- meta descriptions
- social titles/descriptions
- focus keyphrases
- image alt text
- verification and rollback logs

## 4. Approve AI Tasks Before Live Changes

Before `safe-seo-operator` changes a live site, the metadata/alt-text batch must be approved.

Approval should confirm:

- URL
- field
- current value
- proposed value
- rollback value
- approval status

Do not approve unclear claims, pricing, guarantees, reviews, medical/legal language, or anything not visible/supportable on the page.

## 5. Run `safe-seo-operator`

After approval, run SafeSEO only on the AI Tasks file.

Example request:

```text
Run safe-seo-operator on ai_tasks_for_safeseo.csv. Apply only approved Green tasks.
```

SafeSEO must:

- capture old values
- apply approved Green changes only
- verify saved fields
- verify live output where possible
- produce deployment logs
- produce rollback notes

## 6. Re-Run `seocat` After SafeSEO

After SafeSEO creates deployment and verification logs, run `seocat` again on the updated outputs.

Purpose:

- preserve completed SafeSEO work as evidence in the AI task tracker
- refresh Tech Team tasks
- refresh SEO Team tasks
- refresh AI/SafeSEO tasks

## 7. Track Progress In The Same Three Files

Do not create a second tracking system by default.

Use these columns inside the three task files:

- `Task ID`
- `Task Type`
- `Workflow Status`
- `Assigned To`
- `Due Date`
- `Last Updated`
- `Completion Proof`
- `Review Status`
- `Reviewer`
- `Notes`

Examples:

- A developer ticket is a row in `tech_team_tasks.csv`.
- An owner review item is a row in `seo_team_tasks.csv`.
- A SafeSEO approval item is a row in `ai_tasks_for_safeseo.csv`.
- A completed SafeSEO verification item remains in `ai_tasks_for_safeseo.csv` as evidence.

## 8. Hard Rules

Never let AI/SafeSEO or junior operators do these live:

- redirects
- URL/slug changes
- noindex/canonical changes
- schema deployment
- sitemap or robots settings
- theme/plugin/code/server/cache/CDN changes
- form, checkout, login, payment, or lead-capture changes
- publishing unreviewed AI content
- inventing claims, reviews, guarantees, pricing, certifications, or ratings

When uncertain, mark the task as:

```text
Manual Review
```

or:

```text
Dev Ticket
```

## Recommended Short Version

```text
1. Run seocat.
2. Review the three task files.
3. Approve Green AI tasks.
4. Run safe-seo-operator on AI tasks only.
5. Re-run seocat after SafeSEO logs.
6. Send Tech tasks to developers and SEO tasks to SEO team.
7. Track all progress in the same three sheets.
```
