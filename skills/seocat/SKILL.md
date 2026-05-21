---
name: seocat
description: Use this skill when the user asks for /seocat, /seocategory, SEO audit categorization, team handoff docs, Safe SEO routing, manual approval queues, or execution batches for SEO, Dev, AI/SafeSEO, owners, and newbie operators. This skill reuses the local seo skill for the audit plan, safe-seo-operator for approved Green live SEO fixes, and includes the useful batch-packet logic from seo-batch-operator.
metadata:
  version: 1.0.0
---

# SEO Categorization Handoff

## Overview

`seocat` is an orchestration skill for turning an SEO audit into team-ready execution files. It reuses the local `seo` skill for the audit itself, applies the `safe-seo-operator` risk model to separate work into Tech Team, SEO Team, and AI Team handoffs, and creates batch-style task packets for manual review, owner approval, newbie operators, and developers.

Use this when the user says `/seocat`, `/seocategory`, "`$seo` audit and categorize", "give tech/seo/ai handoffs", "create manual review approval batches", or asks to convert an SEO workflow into safe implementation queues.

## Required Skill Reuse

Do not duplicate the full audit logic here. First use the local `seo` skill for discovery, planning, and page-specific SEO recommendations. A typical trigger should be interpreted as:

```text
$seo audit https://example.com
```

Then use `safe-seo-operator` to decide what can be handled by the AI Team and what must be routed to SEO or Tech. Use the integrated execution-batch layer instead of a separate `seo-batch-operator` run unless the user explicitly wants a standalone Phase 2 packet.

## Recommended Run Order

Use `/seocat` as the main orchestrator:

1. Run `/seocat` or `$seo audit {site}` plus categorization to create the first Team SEO, Team Dev, and AI/SafeSEO queues.
2. Send the AI/SafeSEO Green approval pack for manual approval.
3. Run `$safe-seo-operator` only on approved Green live items.
4. Re-run `/seocat` on the SafeSEO logs to refresh team handoffs and execution batches.
5. Give Team SEO and Team Dev their batches. Give newbie operators only packetized verification/draft tasks.

Do not run `seo-batch-operator` separately by default. Its strongest controls are now included here: handoff gaps, preserved SafeSEO evidence, operator packets, developer/admin tickets, owner review queue, batch plan, human review gates, and end-of-batch reporting.

## Workflow

1. Establish the site and scope.
   - Use existing audit outputs if the user references a recent workflow.
   - Otherwise crawl the live site, robots.txt, sitemap(s), core templates, priority pages, metadata, indexability, headings, links, dev/demo leftovers, and performance signals.

2. Run the SEO audit plan.
   - Use `seo` for crawlability, indexability, canonicals, redirects, titles, descriptions, headings, structured data, Core Web Vitals, keyword mapping, internal linking, sitemap/robots, and content strategy recommendations.
   - Save evidence with URLs, current values, observed issue, recommendation, priority, and validation method.

3. Apply Safe SEO classification.
   - Green tasks can be prepared or executed by the AI Team only when the Safe SEO approval gates are satisfied.
   - Yellow tasks require explicit owner approval and are usually SEO planning or Tech implementation.
   - Red tasks go to Tech Team only; do not execute them as Safe SEO.

4. Produce the three primary task queues.
   - Create a dated output folder such as `outputs/{site-slug}-seocat-{YYYYMMDD}`.
   - Generate separate CSV and XLSX files for `Tech Team Tasks`, `SEO Team Tasks`, and `AI Tasks for SafeSEO`.
   - Include enough detail that the receiving team can act without reopening the full audit.

5. Build manual review and execution batches.
   - Preserve completed SafeSEO rows as evidence and rollback references. Do not reassign completed SafeSEO work to operators.
   - Create Green verification/data-entry packets only when the action does not change the live site.
   - Create Yellow draft-only packets for H1, visible content, duplicate/thin content, and internal-link ideas.
   - Create developer/admin tickets for Red and Yellow/Red work.
   - Create owner review items for pricing, review, testimonial, guarantee, legal, medical, factual claim, or "best" language.
   - Create handoff gaps when SafeSEO, GSC, analytics, rollback, owner claim rules, or crawl evidence is missing.

6. Run Safe SEO for the AI Tasks queue.
   - If the user has already approved a metadata or Safe SEO approval pack, apply only approved Green changes with `safe-seo-operator`.
   - If approval is missing, prepare the approval pack and stop before live deployment.
   - After live deployment, verify public output and create deployment, verification, and rollback logs.

7. Final response.
   - Link to the generated skill and handoff files.
   - State what was implemented, what needs approval, and what remains with Tech/SEO.

## Team Categories

### Tech Team

Route tasks here when implementation changes code, theme templates, plugin behavior, redirects, canonicals, robots, sitemap settings, indexing controls, forms, navigation, URLs, server/CDN/cache, performance settings, structured data deployment, or deletion/removal work.

Common Tech Team examples:
- leftover demo pages, old pages, duplicate URLs, and delete/301/noindex decisions
- dev/staging domain links or media dependencies
- redirect mapping and implementation
- canonical/noindex/robots fixes
- schema deployment after SEO approves the content
- visible heading/body/menu/footer/internal-link edits
- Core Web Vitals, image optimization, unused asset cleanup, caching, CDN, theme/plugin work

### SEO Team

Route tasks here when the work is strategy, approval, keyword intent, GSC, sitemap submission instructions, metadata review, schema content approval, content briefs, page purpose, ranking intent, or validation ownership.

Common SEO Team examples:
- updated sitemap recommendation and Google Search Console upload instructions
- metadata approval pack review
- page-to-intent and heading intent maps
- schema recommendation review before Tech deployment
- keyword/content decisions and priority scoring
- deciding whether to keep, merge, redirect, or remove pages
- manual review approvals and rejected/returned packet decisions
- owner review routing for claim-sensitive language

### AI Team

Route tasks here only when they are allowed by `safe-seo-operator` and approval gates are clear. The AI Team can prepare and, after approval, apply Green CMS/SEO-plugin changes.

Common AI Team examples:
- SEO title and meta description updates
- Open Graph/Twitter title and description updates
- focus keyphrase updates
- image alt-text updates in CMS fields when non-destructive
- reports, changelogs, metadata summaries, and verification logs

Schema is not a default AI Safe SEO live fix. Drafting, validating, and recommending schema can be AI/SEO work, but live schema deployment is Yellow or Red depending on the CMS surface and must go through SEO approval and usually Tech implementation.

## Manual Review, Approval, Fix Flow

Every row should land in one of these states:

- `Manual Review`: SEO or owner must review the recommendation before any live work.
- `Approved for SafeSEO`: exact Green field changes are approved and can be run through `safe-seo-operator`.
- `SafeSEO Completed`: live Green change was applied, verified, and preserved as rollback evidence.
- `Draft Only`: newbie operator may prepare a draft, screenshot, or disposition, but cannot publish.
- `Dev Ticket`: developer/admin implementation required.
- `Owner Review`: claim-sensitive wording or business decision requires owner signoff.
- `Blocked Gap`: missing crawl, GSC, analytics, approval, rollback, or owner rules prevent assignment.

The "fix" owner is determined by risk:

- AI/SafeSEO fixes approved Green metadata/social/focus-keyphrase/alt-text fields only.
- Team SEO fixes decisions, approvals, briefs, keyword/page intent, GSC validation, and QA.
- Team Dev fixes redirects, noindex/canonicals, schema deployment, sitemap settings, robots, performance, theme/plugin/code/server/cache/navigation/form surfaces.
- Newbie operators fix nothing live; they verify, screenshot, fill sheets, and prepare drafts only.

## Safe SEO Gates

Follow `safe-seo-operator` exactly:

- Green: audit, reporting, metadata/social metadata/focus keyphrase/alt text after approval, and submitting an existing correct sitemap when authorized.
- Yellow: headings, visible content, internal links, schema, canonicals, noindex, redirects, slugs, menus, sitemap settings, robots, bulk operations, and performance settings.
- Red: theme/code/plugin/server/DNS/CDN/cache/database/payment/login/form changes and any fake or misleading SEO tactic.

Never use admin credentials in final docs. Never include app passwords in outputs. Keep rollback values for any live field edit.

## Required Handoff Columns

Every team CSV/XLSX should include these columns where possible:

```text
Team, URL, Page/Location, Issue, Evidence, Current Value, Recommended Action,
SafeSEO Risk Tier, Approval Gate, Implementation Surface, Verification,
Rollback, Priority, Status, Source File
```

If a source file uses different column names, normalize them into this schema.

## Output Files

Create these files for a standard run:

- `{site}_tech_team_tasks.csv` and `.xlsx`
- `{site}_seo_team_tasks.csv` and `.xlsx`
- `{site}_ai_tasks_for_safeseo.csv` and `.xlsx`
- `{site}_tech_team_handoff.csv` and `.xlsx`
- `{site}_seo_team_handoff.csv` and `.xlsx`
- `{site}_ai_team_handoff.csv` and `.xlsx`
- `{site}_team_summary.csv`
- `{site}_seocat_run_notes.md`
- `{site}_operator_task_packets.csv` and `.xlsx`
- `{site}_developer_admin_tickets.csv` and `.xlsx`
- `{site}_owner_review_queue.csv` and `.xlsx`
- `{site}_batch_plan.csv` and `.xlsx`
- `{site}_handoff_gaps.csv` and `.xlsx`
- `{site}_safeseo_preserved_completed_work.csv` and `.xlsx`
- `{site}_seocat_execution_batch_report.md`

Use `scripts/build_team_handoffs.py` when you already have audit CSVs or a combined action CSV to split into team files.
Use `scripts/build_execution_batches.py` after team handoffs exist to create manual-review, operator, developer/admin, owner, and SafeSEO preservation batches.

Example:

```bash
python3 ~/.codex/skills/seocat/scripts/build_execution_batches.py \
  --site exampleco \
  --website https://example.com \
  --input-dir /path/to/outputs/exampleco-seocat-YYYYMMDD
```

## Validation

Before finalizing:

- Confirm all high-risk tasks are in Tech Team or SEO Team, not AI Team.
- Confirm AI Team actions are Green and approval-gated.
- Confirm schema is not marked as a live Safe SEO fix unless explicit approval and safe CMS surface are documented.
- Confirm completed SafeSEO work is preserved as evidence and not reassigned as operator work.
- Confirm newbie operator packets contain allowed actions, forbidden actions, exact steps, verification, review checklist, rollback, and escalation.
- Confirm owner-sensitive claims are routed to owner review.
- Confirm Team SEO and Team Dev each get their own actionable batch files.
- Confirm CSV files open as valid CSV and XLSX files are generated when spreadsheet dependencies are available.
- Confirm final docs do not expose credentials, tokens, or app passwords.

## References

Load `references/categorization-matrix.md` when the categorization is ambiguous or when the audit has mixed technical and Safe SEO tasks.
