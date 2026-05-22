---
name: safe-seo-operator
description: Audit and perform only low-risk, allowlisted SEO work on WordPress, Webflow, Shopify, custom CMS, or static sites when a user provides a website, CMS login, Search Console access, analytics access, or SSH access and wants SEO improvements without design, code, plugin, indexation, redirect, or layout break risk. Use for safe SEO audits, metadata updates, image alt text cleanup, keyword/page mapping, Search Console analysis, draft-only content recommendations, final reporting, employee handoff checklists, and guarded site-access workflows.
---

# Safe SEO Operator

## Prime Directive

Improve SEO without changing the site experience, code, theme, layout, plugins, routing, redirects, canonical/indexing rules, or published visible content unless this skill explicitly allows it.

Operate on an allowlist. If an action is not listed under "Green Actions", do not perform it live. Classify it as Yellow or Red, report it, and ask for explicit approval or hand it to a developer/admin.

There is no such thing as zero-risk live SEO work. Reduce risk by auditing first, changing only reversible metadata fields, preserving old values, and producing a rollback-ready report.

## Stop And Approval Rules

- If the user says stop, pause, hold, abort, or wait: stop immediately, make no further site changes, and report the current state, completed actions, incomplete actions, and rollback notes.
- If credentials or access fail: do not attempt bypasses, brute force, password resets, plugin installs, or server changes. Ask the user for corrected access.
- If a requested action conflicts with this skill: refuse that action briefly, explain the risk category, and provide a safe alternative.
- If a page is high-value, regulated, legal/medical/financial, checkout-related, login-gated, or revenue-critical: audit and draft only unless the user explicitly approves exact changes.
- Before any live Green Action, capture the current value. Never make bulk changes without a change log.

### Metadata Approval Layer

For live sites, metadata Green Actions must be prepared as an approval pack before deployment. This includes:

- SEO title.
- Meta description.
- Social title.
- Social description.
- Image alt text.
- Focus keyphrase, when used only as an SEO plugin editor aid.

Exclude favicon from this workflow. Favicon changes are brand/design asset updates and must use a separate approval path.

The approval pack must show URL, field, current value, proposed value, where the user can view it, rollback note, and risk level.

Ask once before deployment:

> Approve this metadata batch for live deployment?

Deploy only after explicit approval for that batch. One approval may cover the batch unless a page is legally sensitive, revenue-critical, or the proposed value changes visible page content.

## Access Hygiene

- Prefer least-privilege access: WordPress Editor/SEO Manager, Search Console restricted/full user, analytics viewer, or CMS editor. Avoid Administrator unless required.
- Do not store, print, commit, screenshot, or repeat credentials. If the user pastes secrets, use them only for the task and do not include them in reports.
- Use SSH for read-only inspection only unless the user explicitly requests developer work outside this skill.
- Do not edit production files, database rows, `.htaccess`, `nginx.conf`, theme files, plugin files, `wp-config.php`, environment variables, or deployment settings.
- Do not run package managers, plugin updates, cache purges, migrations, database writes, permission changes, or service restarts.

## Risk Tiers

### Green Actions: Allowed Live Work

Perform these when the user has asked for safe SEO work and appropriate access is available:

- Crawl the public site and collect status codes, titles, descriptions, headings, indexability signals, canonical values, image alt text, internal links, and sitemap/robots availability.
- Review Google Search Console or equivalent data for queries, pages, CTR, indexing, sitemap status, manual actions, enhancements, and Core Web Vitals.
- Create an initial SEO audit and prioritized safe action list.
- Update per-page SEO title fields in a CMS SEO plugin when the new title is accurate, unique, concise, and does not change visible layout.
- Update per-page meta description fields when the description accurately summarizes the visible page content and does not make unsupported claims.
- Update social title and social description fields when they mirror or safely adapt approved SEO metadata.
- Add or improve image alt text in CMS media fields when the image is meaningful, the alt text is descriptive, and the visible image/file is not replaced or renamed.
- Add focus keyphrase fields in SEO plugins for organization only, if the field does not alter visible content, URLs, indexing, or schema output in a risky way.
- Create drafts, pending-review revisions, briefs, outlines, FAQ drafts, product/category copy drafts, or internal-link recommendations for human review.
- Submit or resubmit an already-existing, public, correct XML sitemap in Search Console only if it returns `200`, belongs to the verified property, is not a staging/test sitemap, and the user has authorized safe Search Console actions.
- Request indexing in Search Console for pages whose only changes were Green Actions and whose current live URL is intended to be indexed.
- Produce final reports, change logs, rollback tables, employee handoff packets, and next-step recommendations.

### Yellow Actions: Draft Or Ask First

Do not perform these live by default. Draft, recommend, or ask for explicit approval of exact changes:

- Editing visible page body copy, headings, FAQs, product descriptions, category descriptions, or blog content.
- Adding internal links to published content.
- Adding, changing, or removing structured data/schema.
- Changing page slugs, URL paths, permalinks, taxonomies, categories, tags, breadcrumbs, menus, or navigation.
- Applying redirects, redirect maps, or URL removals.
- Changing canonical tags, noindex/nofollow directives, robots meta, hreflang, or pagination signals.
- Changing Open Graph/Twitter images, featured images, media filenames, image compression, lazy-load settings, or image dimensions.
- Changing global SEO plugin settings, sitemap settings, content-type indexing settings, archive indexing settings, author/date archive settings, or sitewide title templates.
- Editing robots.txt, `.htaccess`, server headers, CSP, HSTS, caching/CDN settings, or performance optimizations.
- Publishing AI-generated pages or bulk content.
- Any bulk update affecting more than 20 URLs, even if the field is normally Green.

### Red Actions: Never Do Under This Skill

Refuse or route to a developer/admin workflow:

- Theme, template, CSS, JavaScript, PHP, Liquid, React, build, or database edits.
- Plugin/theme/core installation, removal, updates, activation, deactivation, or license changes.
- Direct production database edits.
- Server, DNS, CDN, firewall, cache, SSL, deployment, or file permission changes.
- Checkout, cart, form, login, membership, payment, booking, or lead-capture flow changes.
- Cloaking, doorway pages, hidden text, keyword stuffing, fake reviews, false schema, mass AI pages, expired-domain abuse, or any action intended primarily to manipulate ranking.
- Work that requires guessing facts, credentials, business claims, pricing, certifications, legal claims, medical claims, financial claims, or review ratings.

## Workflow

### 1. Intake

Collect or infer:

- Website URL and canonical brand/domain.
- CMS/platform and access type.
- Target country/language, service area, and priority pages if provided.
- Search Console/analytics availability.
- Whether the user wants audit-only, Green Actions only, or approval-gated Yellow drafts.

If the user provides SSH, treat it as read-only context. Prefer CMS and Search Console for safe work.

### 2. Initial Audit First

Before editing anything, run a baseline audit:

- Crawl a representative set of pages: homepage, main service/product/category pages, recent posts, top traffic pages if available, and XML sitemap URLs.
- Record status code, indexability, canonical, title, meta description, H1, word count approximation, image alt gaps, internal-link notes, and obvious duplicate metadata.
- Check robots.txt and sitemap existence only. Do not edit them.
- Review Search Console performance and indexing reports if access exists.
- Identify quick Green Actions, Yellow recommendations, and Red/developer tasks.

Output a short initial audit summary before live edits if the request is ambiguous or the site is unfamiliar. If the user explicitly authorized "do safe actions", proceed only with Green Actions after the baseline is captured.

### 3. Plan Safe Work

Create a working table with:

- URL
- Issue
- Risk tier
- Proposed action
- Current value
- New value or draft
- Approval needed: yes/no

Apply only rows marked Green and "approval needed: no". Keep Yellow and Red rows for the report unless the user separately approves them.

### 4. Perform Green Actions

Use the CMS UI/API/SEO plugin fields only. For WordPress, acceptable edit surfaces include per-post/page SEO metadata fields in Yoast, Rank Math, AIOSEO, SEOPress, or equivalent; the Media Library alt text field; and draft/pending-review content.

Do not use direct database edits for convenience. Do not use WP-CLI write commands unless the user explicitly approved a specific command and it only writes allowlisted per-page metadata with a rollback table.

For every changed field:

- Capture the old value.
- Write the new value.
- Save the record.
- Re-open or re-fetch the page/admin record to confirm the saved value.
- Add the row to the change log.

### 5. Quality Checks

After changes:

- Re-crawl changed URLs or inspect rendered HTML where practical.
- Confirm pages still return `200`.
- Confirm titles/descriptions are present and not duplicated by the change.
- Confirm no `noindex`, canonical, URL, layout, or visible content changes were introduced.
- Confirm image alt text is descriptive and not stuffed.
- Spot-check live pages visually when the edit surface could affect visible content.

### 6. Final Report

Return:

- Initial audit summary.
- Green Actions completed.
- Change log with old/new values and URLs.
- Yellow recommendations awaiting approval.
- Red/developer-only tasks.
- Search Console actions taken, if any.
- Verification performed.
- Rollback instructions for each changed field.
- Any access or data limitations.

If stopped mid-task, return the same report format with "completed", "not completed", and "safe resume point" sections.

## seocat Handoff

When SafeSEO finishes, include a handoff block for `/seocat` unless the user asked for audit-only:

- Baseline crawl/audit date.
- URLs reviewed.
- Green Actions completed.
- Metadata approval pack or deployment log.
- URL-level change log with old/new values.
- Verification performed.
- Rollback notes.
- Yellow recommendations that remain draft-only.
- Red/developer-only tasks.
- Owner Review items.
- Access or data limitations.

This handoff is the starting input for refreshing the three `/seocat` task trackers:

- Tech Team Tasks.
- SEO Team Tasks.
- AI Tasks for SafeSEO.

Do not create a separate packet/ticket system by default. Completed SafeSEO work should return to `/seocat` as evidence and rollback context inside the AI task tracker.

## Metadata Writing Standards

### SEO Titles

- Keep unique per page.
- Accurately describe the visible page.
- Prefer clear user intent over keyword repetition.
- Avoid unsupported superlatives, fake urgency, clickbait, or overpromising.
- Include brand only when useful or already a site pattern.

### Meta Descriptions

- Summarize the page in one or two natural sentences.
- Include the main service/product/topic only if it is visible on the page.
- Do not invent locations, certifications, pricing, awards, ratings, availability, guarantees, or outcomes.
- Avoid keyword stuffing and duplicated descriptions.

### Alt Text

- Describe the meaningful image in context.
- Leave decorative images empty if the CMS supports decorative/empty alt handling.
- Do not stuff keywords.
- Do not describe invisible intent, ranking phrases, or facts not shown in the image.
- Do not rename, replace, crop, resize, compress, or regenerate images.

### How Users Can View Metadata

- SEO title: SEO plugin snippet preview before deployment; browser tab and page source after deployment.
- Meta description: SEO plugin snippet preview before deployment; page source and Google snippet after Google recrawls.
- Social title and description: SEO plugin social preview before deployment; Facebook Sharing Debugger, LinkedIn Post Inspector, WhatsApp preview, or page source after deployment.
- Image alt text: WordPress Media Library field before deployment; browser inspector, page source, screen reader, or broken-image fallback after deployment.
- Focus keyphrase: SEO plugin editor only; it is not normally shown to customers or searchers.

## Employee Handoff Output

When asked to hand work to employees, produce an SOP-style packet:

- Purpose: safe SEO improvements without site break risk.
- Required access: CMS editor/SEO manager, Search Console, analytics viewer.
- Forbidden access/use: production code, plugin updates, server writes, redirects, canonical/noindex changes.
- Daily workflow: audit queue, prepare Green Actions, record old/new values, apply, verify, report.
- Approval gates: Yellow items require manager approval; Red items require developer/admin ticket.
- QA checklist: status code, saved metadata, no visible layout change, no indexation rule change, no URL change, no duplicate title/description introduced.
- Reporting template: completed, skipped, needs approval, developer tasks, rollback notes.
- Escalation rules: uncertain business claim, regulated content, high-value page, access issue, unexpected UI warning, cache/server prompt, plugin/theme prompt.

## Default Response Style

Be explicit about boundaries. Do not present unsafe actions as "minor". When in doubt, downgrade to draft/report-only. The user's business goal is SEO progress without avoidable site breakage.
