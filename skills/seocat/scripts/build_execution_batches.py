#!/usr/bin/env python3
"""Build SEO execution batches from seocat team handoff CSVs."""

from __future__ import annotations

import argparse
import csv
import re
from copy import copy
from pathlib import Path
from typing import Dict, List

PACKET_FIELDS = [
    "Packet ID",
    "Batch",
    "Website",
    "URL",
    "Issue",
    "Risk Tier",
    "Operator Action",
    "Forbidden Actions",
    "Exact Steps",
    "Current Value/Proof",
    "Proposed Value or Draft Location",
    "Verification Method",
    "Human Review Checklist",
    "Rollback Note",
    "Escalation Note",
    "Source File",
    "Original Team",
]

DEV_FIELDS = [
    "Ticket ID",
    "Website",
    "URL",
    "Page/Location",
    "Issue",
    "Risk Tier",
    "Developer/Admin Action",
    "Forbidden Actions",
    "Evidence",
    "Recommended Implementation",
    "Verification Method",
    "Rollback Note",
    "Priority",
    "Status",
    "Source File",
]

OWNER_FIELDS = [
    "Owner Review ID",
    "Website",
    "URL",
    "Issue",
    "Claim/Decision Area",
    "Why Owner Review Is Needed",
    "Current Value/Proof",
    "Proposed Value or Draft",
    "Allowed Action Before Approval",
    "Forbidden Actions",
    "Reviewer Checklist",
    "Escalation Note",
    "Source File",
]

BATCH_FIELDS = [
    "Batch ID",
    "Batch Name",
    "Risk Tier",
    "Count",
    "Who Executes",
    "Human Gate",
    "Allowed Actions",
    "Forbidden Actions",
    "Exit Criteria",
]

GAP_FIELDS = [
    "Gap ID",
    "Area",
    "Severity",
    "Finding",
    "Impact",
    "Required Follow-up",
    "Assignment Status",
]

PRESERVED_FIELDS = [
    "Reference ID",
    "Website",
    "URL",
    "Page/Location",
    "Issue",
    "Evidence Type",
    "Status",
    "Current Value",
    "Recorded Value/Action",
    "Verification",
    "Rollback Note",
    "Source File",
]


def clean(value: object) -> str:
    return str(value or "").replace("\r", " ").replace("\n", " ").strip()


def read_csv(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def read_first_existing(paths: List[Path]) -> List[Dict[str, str]]:
    for path in paths:
        if path.exists():
            return read_csv(path)
    return []


def write_csv(path: Path, fields: List[str], rows: List[Dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_xlsx(path: Path, fields: List[str], rows: List[Dict[str, str]], title: str) -> bool:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
    except Exception:
        return False

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = title[:31]
    sheet.append(fields)

    fill = PatternFill("solid", fgColor="D9EAF7")
    for cell in sheet[1]:
        cell.font = Font(bold=True)
        cell.fill = fill

    for row in rows:
        sheet.append([row.get(field, "") for field in fields])

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for col in sheet.columns:
        width = min(max(len(str(cell.value or "")) for cell in col) + 2, 55)
        sheet.column_dimensions[col[0].column_letter].width = max(12, width)
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            alignment = copy(cell.alignment)
            alignment.wrap_text = True
            alignment.vertical = "top"
            cell.alignment = alignment

    workbook.save(path)
    return True


def truthy(value: str) -> bool:
    return bool(clean(value))


def row_text(row: Dict[str, str], keys: List[str]) -> str:
    return " ".join(clean(row.get(key, "")) for key in keys)


def add_packet(
    rows: List[Dict[str, str]],
    packet_id: str,
    batch: str,
    website: str,
    row: Dict[str, str],
    risk: str,
    action: str,
    forbidden: str,
    steps: str,
    proposed: str,
    verify: str,
    review: str,
    rollback: str,
    escalation: str,
) -> None:
    rows.append(
        {
            "Packet ID": packet_id,
            "Batch": batch,
            "Website": website,
            "URL": clean(row.get("URL")),
            "Issue": clean(row.get("Issue")),
            "Risk Tier": risk,
            "Operator Action": action,
            "Forbidden Actions": forbidden,
            "Exact Steps": steps,
            "Current Value/Proof": clean(row.get("Evidence")) or clean(row.get("Current Value")),
            "Proposed Value or Draft Location": proposed,
            "Verification Method": verify,
            "Human Review Checklist": review,
            "Rollback Note": rollback,
            "Escalation Note": escalation,
            "Source File": clean(row.get("Source File")),
            "Original Team": clean(row.get("Team")),
        }
    )


def build_operator_packets(website: str, seo_rows: List[Dict[str, str]]) -> List[Dict[str, str]]:
    packets: List[Dict[str, str]] = []

    green_sitemap = [
        row
        for row in seo_rows
        if "sitemap" in clean(row.get("Source File")).lower()
        and "intended public page" in clean(row.get("Evidence")).lower()
        and "green" in clean(row.get("SafeSEO Risk Tier")).lower()
    ]
    for index, row in enumerate(green_sitemap, 1):
        add_packet(
            packets,
            f"GREEN-VERIFY-{index:03d}",
            "B01 Green sitemap/indexability verification",
            website,
            row,
            "Green verification only",
            "Verify URL status, final URL, canonical, robots/indexability, and sitemap inclusion. Record proof only.",
            "Do not log in. Do not change sitemap, robots, canonical, noindex, redirects, URL slugs, content, menus, plugins, or settings.",
            "1. Open the URL. 2. Record final URL and status if available. 3. Check source or SEO extension for canonical and robots. 4. Confirm it is intended to remain public. 5. Capture proof. 6. Mark Pass, Fail, or Escalate.",
            "Fill verification columns in the task sheet; do not make website changes.",
            "Screenshot plus status/final URL/canonical/robots notes. Escalate if URL is not 200, non-indexable, wrong canonical, or unexpectedly redirected.",
            "Reviewer confirms evidence is complete and no live CMS/admin change was made.",
            "No live change expected; if any accidental change occurs, stop work and escalate immediately.",
            "Escalate to SEO lead if status/canonical/robots differs from expected public indexable page.",
        )

    h1_rows = [row for row in seo_rows if "heading_intent" in clean(row.get("Source File")).lower()]
    for index, row in enumerate(h1_rows, 1):
        add_packet(
            packets,
            f"YELLOW-H1-{index:03d}",
            "B02 H1 and visible-content draft fixes",
            website,
            row,
            "Yellow draft only",
            "Prepare a draft-only H1/content intent recommendation; do not publish or edit the live page.",
            "Do not change live H1, body copy, menus, layout, URL, title, meta, schema, noindex, canonical, or redirects.",
            "1. Open the URL. 2. Screenshot current H1 or note if missing. 3. Copy current H1 and recommended intent. 4. Draft the exact suggested H1/action in the packet sheet. 5. Mark Ready for SEO Review. 6. Escalate pricing/review/claim-sensitive wording to owner review.",
            clean(row.get("Recommended Action")),
            "Reviewer compares screenshot, current H1, recommended intent, and draft wording before any CMS edit is assigned.",
            "SEO reviewer confirms the draft matches page intent, is accurate, and is not published live.",
            "No live change expected. If the live H1 is edited accidentally, restore the previous H1 from Current Value/Proof and escalate.",
            "Escalate to SEO lead for approval; escalate to owner if wording involves pricing, reviews, testimonials, guarantees, or factual claims.",
        )

    duplicate_rows = [
        row
        for row in seo_rows
        if "potential duplicate/thin/unclear" in clean(row.get("Evidence")).lower()
    ]
    for index, row in enumerate(duplicate_rows, 1):
        add_packet(
            packets,
            f"YELLOW-DUP-{index:03d}",
            "B03 Duplicate/thin content review",
            website,
            row,
            "Yellow draft/review only",
            "Inspect the URL and prepare a duplicate/thin-content disposition draft only.",
            "Do not noindex, canonicalize, redirect, delete, merge, rewrite, publish, or remove from sitemap.",
            "1. Open the URL. 2. Screenshot the page. 3. Record title, H1, visible topic, and whether content appears unique. 4. Compare to nearby duplicate URLs if obvious. 5. Draft a disposition: Keep, Improve, Merge candidate, Redirect candidate, or Noindex candidate. 6. Attach evidence for SEO review.",
            "Draft disposition only; no live implementation.",
            "SEO reviewer checks screenshot, URL comparison, and disposition before any Tech ticket is created.",
            "Reviewer confirms no live URL/indexing/content changes were made.",
            "No live change expected. If any live change occurs, stop and escalate to restore prior state.",
            "Escalate to SEO lead if the operator cannot determine whether the page is unique or valuable.",
        )

    return packets


def build_developer_tickets(website: str, tech_rows: List[Dict[str, str]]) -> List[Dict[str, str]]:
    tickets: List[Dict[str, str]] = []
    skip_broad = {"Sitemap cleanup/noindex/redirects", "Performance cleanup"}
    for row in tech_rows:
        if clean(row.get("Issue")) in skip_broad and "safe_seo_working_plan" in clean(row.get("Source File")):
            continue
        tickets.append(
            {
                "Ticket ID": f"DEV-{len(tickets) + 1:03d}",
                "Website": website,
                "URL": clean(row.get("URL")),
                "Page/Location": clean(row.get("Page/Location")),
                "Issue": clean(row.get("Issue")),
                "Risk Tier": clean(row.get("SafeSEO Risk Tier")),
                "Developer/Admin Action": "Developer/admin implementation only. Review evidence, implement in staging where possible, then schedule production release after approval.",
                "Forbidden Actions": "Do not assign to newbie operators as live work. Do not change production redirects, canonicals, noindex, schema, robots, sitemap settings, theme, plugins, cache/CDN, forms, or navigation without approval and rollback plan.",
                "Evidence": clean(row.get("Evidence")),
                "Recommended Implementation": clean(row.get("Recommended Action")),
                "Verification Method": clean(row.get("Verification")) or "QA live URL, source, status, canonical/robots/indexing state, and visual layout after implementation.",
                "Rollback Note": clean(row.get("Rollback")) or "Record current state before changes and restore if QA fails.",
                "Priority": clean(row.get("Priority")),
                "Status": clean(row.get("Status")),
                "Source File": clean(row.get("Source File")),
            }
        )
    return tickets


def build_owner_queue(website: str, seo_rows: List[Dict[str, str]]) -> List[Dict[str, str]]:
    owner_patterns = re.compile(
        r"\b(pricing|price|deposit|refund|guarantee|testimonial|rating|client feedback|customer feedback|reviews)\b",
        re.I,
    )
    rows: List[Dict[str, str]] = []
    seen = set()
    for row in seo_rows:
        source = clean(row.get("Source File"))
        if not (source.endswith("heading_intent_map.csv") or source.endswith("metadata_summary.csv")):
            continue
        if source.endswith("metadata_summary.csv"):
            text = row_text(row, ["URL", "Evidence", "Current Value"])
        else:
            text = row_text(row, ["URL", "Evidence", "Current Value", "Recommended Action"])
        if not owner_patterns.search(text):
            continue
        key = (clean(row.get("URL")), clean(row.get("Issue")), source)
        if key in seen:
            continue
        seen.add(key)
        area = "Owner-sensitive claim"
        if re.search(r"pricing|price|deposit|refund", text, re.I):
            area = "Pricing/deposit claims"
        elif re.search(r"reviews|feedback|testimonial|rating", text, re.I):
            area = "Reviews/testimonials/feedback claims"
        rows.append(
            {
                "Owner Review ID": f"OWNER-{len(rows) + 1:03d}",
                "Website": website,
                "URL": clean(row.get("URL")),
                "Issue": clean(row.get("Issue")),
                "Claim/Decision Area": area,
                "Why Owner Review Is Needed": "The wording touches an owner-sensitive business claim area and should be confirmed before live visible/content or metadata changes are treated as final.",
                "Current Value/Proof": clean(row.get("Evidence")) or clean(row.get("Current Value")),
                "Proposed Value or Draft": clean(row.get("Recommended Action")) if not source.endswith("metadata_summary.csv") else clean(row.get("Current Value")),
                "Allowed Action Before Approval": "Draft/review only. Collect proof and ask owner/SEO lead to approve wording or provide corrected language.",
                "Forbidden Actions": "Do not publish, rewrite claims, invent testimonials, alter pricing/deposit/refund language, or mark as complete without owner approval.",
                "Reviewer Checklist": "Owner confirms factual accuracy, compliance, customer-facing wording, and any required supporting proof.",
                "Escalation Note": "If owner does not approve, return to SEO lead for revised wording or rollback request if already live.",
                "Source File": source,
            }
        )
    return rows


def build_preserved(website: str, ai_rows: List[Dict[str, str]]) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    preserve_tokens = [
        "metadata_approval",
        "metadata_deployment",
        "metadata_verification",
        "admin_field_verification",
    ]
    for row in ai_rows:
        source = clean(row.get("Source File"))
        if not any(token in source for token in preserve_tokens):
            continue
        rows.append(
            {
                "Reference ID": f"SAFESEO-REF-{len(rows) + 1:03d}",
                "Website": website,
                "URL": clean(row.get("URL")),
                "Page/Location": clean(row.get("Page/Location")),
                "Issue": clean(row.get("Issue")),
                "Evidence Type": "SafeSEO completed/approval/deployment/verification evidence",
                "Status": clean(row.get("Status")),
                "Current Value": clean(row.get("Current Value")),
                "Recorded Value/Action": clean(row.get("Recommended Action")),
                "Verification": clean(row.get("Verification")),
                "Rollback Note": clean(row.get("Rollback")),
                "Source File": source,
            }
        )
    return rows


def build_gaps(input_dir: Path, preserved_count: int) -> List[Dict[str, str]]:
    gaps: List[Dict[str, str]] = []
    if preserved_count:
        gaps.append(
            {
                "Gap ID": "GAP-001",
                "Area": "SafeSEO source of truth",
                "Severity": "Low",
                "Finding": "SafeSEO approval, deployment, and verification rows are present; treat them as preserved evidence, not newbie work.",
                "Impact": "Prevents re-running completed metadata work.",
                "Required Follow-up": "Use preserved rows for rollback and verification references.",
                "Assignment Status": "Closed by preservation output.",
            }
        )
    if not list(input_dir.glob("*gsc*")) and not list(input_dir.glob("*search_console*")):
        gaps.append(
            {
                "Gap ID": f"GAP-{len(gaps) + 1:03d}",
                "Area": "Search Console data",
                "Severity": "Low",
                "Finding": "No GSC export was detected in the input folder.",
                "Impact": "Index coverage and sitemap validation rely on public checks rather than GSC evidence.",
                "Required Follow-up": "Add a GSC export before index-coverage-specific batches.",
                "Assignment Status": "Open limitation.",
            }
        )
    if not list(input_dir.glob("*analytics*")) and not list(input_dir.glob("*ga4*")):
        gaps.append(
            {
                "Gap ID": f"GAP-{len(gaps) + 1:03d}",
                "Area": "Analytics data",
                "Severity": "Low",
                "Finding": "No analytics export was detected in the input folder.",
                "Impact": "Redirect/delete priority cannot be weighted by traffic or conversions.",
                "Required Follow-up": "Review analytics before deleting, noindexing, or redirecting pages.",
                "Assignment Status": "Open limitation.",
            }
        )
    return gaps


def build_batch_plan(
    preserved: List[Dict[str, str]],
    packets: List[Dict[str, str]],
    tickets: List[Dict[str, str]],
    owners: List[Dict[str, str]],
) -> List[Dict[str, str]]:
    def count_batch(name: str) -> int:
        return sum(1 for row in packets if row["Batch"] == name)

    return [
        {
            "Batch ID": "B00",
            "Batch Name": "SafeSEO preservation check",
            "Risk Tier": "Reference only",
            "Count": str(len(preserved)),
            "Who Executes": "SEO lead/reviewer",
            "Human Gate": "Confirm completed metadata is not reassigned",
            "Allowed Actions": "Use as evidence and rollback reference",
            "Forbidden Actions": "Do not re-run completed live metadata as operator work",
            "Exit Criteria": "Deployment and verification logs retained",
        },
        {
            "Batch ID": "B01",
            "Batch Name": "Green sitemap/indexability verification",
            "Risk Tier": "Green",
            "Count": str(count_batch("B01 Green sitemap/indexability verification")),
            "Who Executes": "Newbie operator",
            "Human Gate": "Reviewer checks proof after batch",
            "Allowed Actions": "Verify URL, status, canonical, robots/indexability, screenshot",
            "Forbidden Actions": "No CMS/admin/settings/content changes",
            "Exit Criteria": "All URLs marked Pass/Fail/Escalate with proof",
        },
        {
            "Batch ID": "B02",
            "Batch Name": "H1 and visible-content draft fixes",
            "Risk Tier": "Yellow draft only",
            "Count": str(count_batch("B02 H1 and visible-content draft fixes")),
            "Who Executes": "Newbie operator drafts; SEO reviews",
            "Human Gate": "SEO approval required before live CMS edit",
            "Allowed Actions": "Draft H1/content-intent recommendations only",
            "Forbidden Actions": "No live edits or publishing",
            "Exit Criteria": "Drafts ready for SEO review",
        },
        {
            "Batch ID": "B03",
            "Batch Name": "Duplicate/thin content review",
            "Risk Tier": "Yellow draft/review only",
            "Count": str(count_batch("B03 Duplicate/thin content review")),
            "Who Executes": "Newbie operator gathers proof; SEO reviews",
            "Human Gate": "SEO lead approves disposition before Tech ticket",
            "Allowed Actions": "Screenshot and draft Keep/Improve/Merge/Redirect/Noindex candidate",
            "Forbidden Actions": "No redirect/noindex/canonical/delete/publish",
            "Exit Criteria": "Each URL has evidence and draft disposition",
        },
        {
            "Batch ID": "B04",
            "Batch Name": "Developer/admin ticket queue",
            "Risk Tier": "Red / Yellow-Red",
            "Count": str(len(tickets)),
            "Who Executes": "Developer/admin only",
            "Human Gate": "Owner/SEO approval and release plan",
            "Allowed Actions": "Implement approved technical fixes in controlled workflow",
            "Forbidden Actions": "No newbie live execution",
            "Exit Criteria": "Tickets accepted, staged, QAed, and rollback-ready",
        },
        {
            "Batch ID": "B05",
            "Batch Name": "Owner review queue",
            "Risk Tier": "Owner Review",
            "Count": str(len(owners)),
            "Who Executes": "Owner/SEO lead",
            "Human Gate": "Owner signs off factual claims",
            "Allowed Actions": "Approve, edit, or reject claim-sensitive language",
            "Forbidden Actions": "No unapproved claims or invented proof",
            "Exit Criteria": "Owner decision recorded",
        },
    ]


def write_report(
    path: Path,
    website: str,
    input_dir: Path,
    out_dir: Path,
    packets: List[Dict[str, str]],
    tickets: List[Dict[str, str]],
    owners: List[Dict[str, str]],
    preserved: List[Dict[str, str]],
    gaps: List[Dict[str, str]],
) -> None:
    green_count = sum(1 for row in packets if row["Risk Tier"].startswith("Green"))
    yellow_count = sum(1 for row in packets if row["Risk Tier"].startswith("Yellow"))
    report = f"""# SEO Cat Execution Batch Report

Website: {website}
Input folder: `{input_dir}`
Output folder: `{out_dir}`

## SafeSEO Handoff Status

Status: usable with documented gaps.

Completed SafeSEO work is preserved as reference evidence and is not reassigned as newbie operator work.

- Preserved SafeSEO reference rows: {len(preserved)}
- Operator task packets: {len(packets)}
- Developer/admin tickets: {len(tickets)}
- Owner review items: {len(owners)}
- Handoff gaps/limitations: {len(gaps)}

## Issue Classification Summary

| Queue | Count | Notes |
| --- | ---: | --- |
| Green operator packets | {green_count} | Verification/data-entry only. |
| Yellow draft/review operator packets | {yellow_count} | Draft and review only. |
| Developer/admin tickets | {len(tickets)} | No newbie live execution. |
| Owner Review items | {len(owners)} | Claim-sensitive wording or business decisions. |
| Preserved SafeSEO rows | {len(preserved)} | Approval/deployment/verification evidence. |

## Recommended Workflow

1. Run `/seocat` to audit/categorize and create Team SEO, Team Dev, and AI/SafeSEO queues.
2. Run `$safe-seo-operator` only on approved Green AI/SafeSEO items.
3. Re-run `/seocat` on the SafeSEO logs to refresh handoffs and execution batches.
4. Give operator packets to newbie operators, developer tickets to Tech, and approval queues to SEO/owner.

## Manual Review Approval Fix Flow

- Manual review: SEO/owner reviews metadata, H1 drafts, sitemap disposition, and claim-sensitive wording.
- Approval: approved Green metadata goes to SafeSEO; approved Yellow drafts go to a controlled CMS/developer workflow.
- Fix: only the correct owner executes the fix. AI/SafeSEO handles approved Green fields; Tech handles Red/Yellow-Red work; SEO handles decisions and QA.
- Verification: every batch needs proof, reviewer signoff, and rollback notes before the next batch starts.

## Operator Rules

Operators may verify, screenshot, and draft. Operators must not log into admin or change live content, metadata, URLs, redirects, canonicals, noindex, schema, sitemap, robots, menus, theme, plugins, cache/CDN, forms, or navigation.

## End-Of-Batch Report Template

- Batch ID:
- Date completed:
- Operator/reviewer:
- Packets assigned:
- Packets completed:
- Packets blocked:
- Packets returned for correction:
- Packets escalated:
- Proof folder/link:
- Reviewer approval:
- Notes/risks:
- Next batch allowed: Yes/No
"""
    path.write_text(report, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", required=True, help="Site slug used in filenames, e.g. exampleco")
    parser.add_argument("--website", required=True, help="Website URL shown in packet files")
    parser.add_argument("--input-dir", required=True, type=Path, help="Directory containing seocat team handoff CSVs")
    parser.add_argument("--out-dir", type=Path, help="Output directory. Defaults to input directory")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    out_dir = args.out_dir or args.input_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    ai_rows = read_first_existing(
        [
            args.input_dir / f"{args.site}_ai_tasks_for_safeseo.csv",
            args.input_dir / f"{args.site}_ai_team_handoff.csv",
        ]
    )
    seo_rows = read_first_existing(
        [
            args.input_dir / f"{args.site}_seo_team_tasks.csv",
            args.input_dir / f"{args.site}_seo_team_handoff.csv",
        ]
    )
    tech_rows = read_first_existing(
        [
            args.input_dir / f"{args.site}_tech_team_tasks.csv",
            args.input_dir / f"{args.site}_tech_team_handoff.csv",
        ]
    )

    packets = build_operator_packets(args.website, seo_rows)
    tickets = build_developer_tickets(args.website, tech_rows)
    owners = build_owner_queue(args.website, seo_rows)
    preserved = build_preserved(args.website, ai_rows)
    gaps = build_gaps(args.input_dir, len(preserved))
    batch_plan = build_batch_plan(preserved, packets, tickets, owners)

    outputs = [
        ("operator_task_packets", PACKET_FIELDS, packets, "Packets"),
        ("developer_admin_tickets", DEV_FIELDS, tickets, "Dev Tickets"),
        ("owner_review_queue", OWNER_FIELDS, owners, "Owner Review"),
        ("batch_plan", BATCH_FIELDS, batch_plan, "Batch Plan"),
        ("safeseo_preserved_completed_work", PRESERVED_FIELDS, preserved, "SafeSEO Ref"),
        ("handoff_gaps", GAP_FIELDS, gaps, "Gaps"),
    ]
    for stem, fields, rows, title in outputs:
        csv_path = out_dir / f"{args.site}_{stem}.csv"
        xlsx_path = out_dir / f"{args.site}_{stem}.xlsx"
        write_csv(csv_path, fields, rows)
        write_xlsx(xlsx_path, fields, rows, title)

    write_report(
        out_dir / f"{args.site}_seocat_execution_batch_report.md",
        args.website,
        args.input_dir,
        out_dir,
        packets,
        tickets,
        owners,
        preserved,
        gaps,
    )

    print(f"Wrote execution batches to {out_dir}")
    print(
        f"operator_packets={len(packets)} developer_tickets={len(tickets)} "
        f"owner_review={len(owners)} preserved={len(preserved)} gaps={len(gaps)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
