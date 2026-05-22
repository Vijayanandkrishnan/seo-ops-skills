# seocat Categorization Matrix

Use this matrix after an SEO audit and before assigning work to teams.

## Tech Team

Assign to Tech Team when the fix changes infrastructure, code, theme templates, plugin settings, indexing controls, redirects, visible page structure, or performance configuration.

| Signal | Examples | SafeSEO tier |
| --- | --- | --- |
| Dev/demo leftovers | staging links, demo pages, lorem ipsum pages, old contact pages | Yellow/Red |
| Redirects and removals | 301s, deletes, merges, noindex, sitemap exclusion | Yellow/Red |
| Indexing controls | canonical tags, noindex, robots.txt, sitemap settings | Yellow |
| Schema deployment | JSON-LD live implementation, schema plugin settings | Yellow/Red |
| Visible UX/content structure | H1/body edits, menus, footer, internal links | Yellow |
| Performance | LCP, INP, CLS, caching, CDN, unused JS/CSS, image processing | Red/developer |
| Platform risk | theme, plugin, server, DNS, CDN, database, forms, login, payments | Red |

## SEO Team

Assign to SEO Team when the task is decision-making, approval, prioritization, search intent, Search Console, or content strategy.

| Signal | Examples | SafeSEO tier |
| --- | --- | --- |
| GSC and sitemaps | sitemap submission instructions, coverage validation, index inspection | Green audit unless settings change |
| Approval gates | metadata approval, schema approval, redirect/noindex decisions | Green/Yellow decision |
| Intent mapping | page intent, H1 recommendation, keyword mapping, content brief | Yellow if visible implementation |
| Page disposition | keep/remove/merge/redirect/noindex decisions | Yellow/Red before implementation |
| Reporting | audit summary, priority plan, validation checklist | Green |

## AI Team

Assign to AI Team only when the Safe SEO Operator allows it and the approval gate is satisfied.

| Signal | Examples | SafeSEO tier |
| --- | --- | --- |
| Metadata fields | SEO title, meta description, OG/Twitter title and description | Green with approval |
| SEO plugin fields | focus keyphrase, snippet preview text | Green with approval |
| Image fields | alt text in CMS media fields, if non-destructive | Green with approval |
| Drafting | metadata options, schema drafts, content brief drafts | Green if not live |
| Verification | public metadata checks, admin field checks, changelog, rollback log | Green |

## Special Cases

- Schema is safe to research, draft, and validate. Live schema deployment is not a default AI Safe SEO fix.
- H1 and visible page copy recommendations can be SEO Team deliverables, but live edits are Yellow and need approval.
- Sitemap upload to GSC can be Green only when submitting an existing correct sitemap with authorization. Changing sitemap plugin settings is Yellow.
- Bulk edits over 20 URLs require explicit batching, approval, and rollback notes.
- Any credential, password, token, or app password must be excluded from handoff docs.

## Three Tracker Model

`seocat` should create one clear set of progress trackers:

| Tracker | Owner | Includes | Excludes |
| --- | --- | --- | --- |
| Tech Team Tasks | Developers/admins | Redirects, noindex/canonicals, schema deployment, robots/sitemap settings, performance, code/theme/plugin/server/cache/navigation/form work | AI/SafeSEO live work |
| SEO Team Tasks | SEO lead/team | Manual review, intent, metadata approval, H1/content drafts, sitemap/GSC decisions, page disposition, owner review | Developer-only implementation |
| AI Tasks for SafeSEO | AI/SafeSEO operator | Approved or approval-ready Green metadata, social metadata, focus keyphrase, alt text, verification, deployment logs, rollback evidence | Yellow/Red changes, schema deployment, redirects, noindex/canonicals |

Any old "ticket", "packet", "owner review", or "approval pack" concept should be represented as a `Task Type` inside one of these three trackers instead of becoming a separate file by default.

Manual-review state names:

- Manual Review
- Approved for SafeSEO
- SafeSEO Completed
- Draft Only
- Dev Ticket
- Owner Review
- Blocked Gap
