# SEO Ops Skills

Public Codex/Claude-style skills for safe SEO operations.

## Included Skills

- `safe-seo-operator`: approval-gated safe SEO work for audits, metadata, alt text, reporting, rollback notes, and strict Green/Yellow/Red risk boundaries.
- `seocat`: SEO categorization and execution routing. It turns audit and SafeSEO outputs into three progress trackers: Tech Team Tasks, SEO Team Tasks, and AI Tasks for SafeSEO.

## Recommended Workflow

1. Run `seocat` to audit/categorize and produce three primary task queues:
   - Tech Team Tasks
   - SEO Team Tasks
   - AI Tasks for SafeSEO
2. Run `safe-seo-operator` only on approved Green items from the AI Tasks queue.
3. Re-run `seocat` on the SafeSEO logs to refresh the same three team task trackers.

For a simple step-by-step operating procedure, see [SOP.md](SOP.md).

## Safety Model

- AI/SafeSEO may handle approved Green metadata, social metadata, focus keyphrase, alt text, verification, reports, and rollback logs.
- SEO Team owns intent, approvals, sitemap/GSC decisions, page disposition, content briefs, and QA.
- Tech Team owns redirects, noindex/canonicals, schema deployment, sitemap settings, robots, performance, theme/plugin/code/server/cache/navigation/form work.
- Manual review, owner approval, developer/admin work, SafeSEO approval, and completion tracking should live inside the three task trackers as task types/statuses, not separate default files.

## Install

Copy the skill folders into your local skills directory:

```bash
mkdir -p ~/.codex/skills
cp -R skills/seocat ~/.codex/skills/
cp -R skills/safe-seo-operator ~/.codex/skills/
```

Then invoke them by name in Codex/Claude environments that support local skills.

## Public Packaging Notes

This repository contains only reusable skill instructions and helper scripts. It does not include client outputs, credentials, CMS exports, Search Console data, or private audit artifacts.
