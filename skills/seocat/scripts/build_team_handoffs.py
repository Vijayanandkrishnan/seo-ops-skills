#!/usr/bin/env python3
"""Split SEO audit CSV rows into three team task trackers."""

from __future__ import annotations

import argparse
import csv
import re
from copy import copy
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

FIELDS = [
    "Task ID",
    "Team",
    "Task Type",
    "Workflow Status",
    "Assigned To",
    "Due Date",
    "Last Updated",
    "URL",
    "Page/Location",
    "Issue",
    "Evidence",
    "Current Value",
    "Recommended Action",
    "SafeSEO Risk Tier",
    "Approval Gate",
    "Implementation Surface",
    "Verification",
    "Rollback",
    "Priority",
    "Completion Proof",
    "Review Status",
    "Reviewer",
    "Notes",
    "Source Status",
    "Source File",
]

TECH_TERMS = re.compile(
    r"\b("
    r"dev|demo|staging|redirect|301|delete|remove|noindex|canonical|robots|"
    r"sitemap setting|exclude from sitemap|slug|url structure|theme|template|"
    r"plugin|server|dns|cdn|cache|database|form|login|payment|performance|"
    r"core web vital|lcp|inp|cls|asset|javascript|css|schema|json-ld|"
    r"h1|heading|visible|body|menu|footer|navigation|internal link|404"
    r")\b",
    re.I,
)

AI_TERMS = re.compile(
    r"\b("
    r"seo title|title tag|meta description|metadata|open graph|og:|twitter|"
    r"social title|social description|focus keyphrase|alt text|image alt|"
    r"deployment log|verification log|admin field verification"
    r")\b",
    re.I,
)

SEO_TERMS = re.compile(
    r"\b("
    r"search console|gsc|sitemap upload|intent|keyword|approval|strategy|"
    r"content brief|page purpose|metadata summary|sitemap action|coverage|"
    r"index inspection|schema recommendation|schema approval"
    r")\b",
    re.I,
)

RED_TERMS = re.compile(
    r"\b(theme|template|plugin|server|dns|cdn|cache|database|form|login|payment|code)\b",
    re.I,
)

YELLOW_TERMS = re.compile(
    r"\b(schema|redirect|301|delete|remove|noindex|canonical|robots|sitemap setting|slug|"
    r"h1|heading|visible|body|menu|footer|navigation|internal link|performance|lcp|inp|cls)\b",
    re.I,
)

GREEN_TERMS = re.compile(
    r"\b(metadata|seo title|meta description|social title|social description|focus keyphrase|"
    r"alt text|audit|report|verification|deployment log|sitemap upload|gsc)\b",
    re.I,
)


def clean(value: object) -> str:
    return str(value or "").replace("\r", " ").replace("\n", " ").strip()


def get(row: Dict[str, str], *names: str) -> str:
    lowered = {key.lower().strip(): value for key, value in row.items()}
    for name in names:
        value = lowered.get(name.lower())
        if clean(value):
            return clean(value)
    return ""


def joined(row: Dict[str, str], source_name: str) -> str:
    return " ".join([source_name] + [clean(v) for v in row.values()])


def infer_risk(row: Dict[str, str], source_name: str) -> str:
    explicit = get(row, "Safe SEO risk tier", "SafeSEO Risk Tier", "Risk level")
    if explicit:
        return explicit

    source_l = source_name.lower()
    if any(token in source_l for token in ["metadata_deployment", "metadata_verification", "admin_field_verification"]):
        return "Green: Safe SEO deployment/verification log"
    if "metadata_summary" in source_l:
        return "Green: metadata summary for SEO review"

    text = joined(row, source_name)
    if RED_TERMS.search(text):
        return "Red: developer/platform change"
    if YELLOW_TERMS.search(text):
        return "Yellow: approval/developer change"
    if GREEN_TERMS.search(text):
        return "Green: Safe SEO allowed with approval where required"
    return "Needs review"


def infer_team(row: Dict[str, str], source_name: str, risk: str) -> str:
    explicit = get(row, "Team", "Owner", "Team Owner")
    if explicit:
        if "tech" in explicit.lower():
            return "Tech Team"
        if "ai" in explicit.lower():
            return "AI Team"
        if "seo" in explicit.lower():
            return "SEO Team"

    text = joined(row, source_name)
    risk_l = risk.lower()
    source_l = source_name.lower()

    has_red = bool(re.search(r"\bred\b", risk_l))
    has_yellow = bool(re.search(r"\byellow\b", risk_l))

    if any(token in source_l for token in ["metadata_approval", "metadata_deployment", "metadata_verification", "admin_field_verification"]):
        return "AI Team"
    if "safe_seo_working_plan" in source_l and not has_red and not has_yellow:
        return "AI Team"
    if any(token in source_l for token in ["metadata_summary", "sitemap_action", "heading_intent"]):
        return "SEO Team"
    if any(token in source_l for token in ["dev_demo", "leftover", "performance_cleanup"]):
        return "Tech Team"

    if has_red or RED_TERMS.search(text):
        return "Tech Team"
    if has_yellow and TECH_TERMS.search(text):
        return "Tech Team"
    if AI_TERMS.search(text) and not has_red and not has_yellow:
        return "AI Team"
    if SEO_TERMS.search(text):
        return "SEO Team"
    if TECH_TERMS.search(text):
        return "Tech Team"
    if re.search(r"\bgreen\b", risk_l):
        return "SEO Team"
    return "SEO Team"


def infer_approval(team: str, risk: str, status: str) -> str:
    risk_l = risk.lower()
    status_l = status.lower()
    has_red = bool(re.search(r"\bred\b", risk_l))
    if team == "AI Team":
        if "saved" in status_l or "completed" in status_l or "checked" in status_l:
            return "Approved batch already deployed; keep rollback values"
        return "SEO/client approval required before live deployment"
    if team == "Tech Team":
        if has_red:
            return "Developer approval and site-owner authorization required"
        return "SEO/client approval required before developer implementation"
    return "SEO owner review and approval required"


def infer_surface(team: str, text: str) -> str:
    if team == "AI Team":
        return "CMS SEO plugin fields / media fields"
    if team == "Tech Team":
        if re.search(r"performance|lcp|inp|cls|cache|cdn|asset|javascript|css", text, re.I):
            return "Theme/plugin/performance stack"
        if re.search(r"redirect|301|noindex|canonical|robots|sitemap|schema", text, re.I):
            return "CMS/admin SEO settings or code"
        return "Developer-controlled CMS/theme surface"
    return "SEO planning, approval, GSC, and validation"


def infer_verification(team: str, text: str) -> str:
    if team == "AI Team":
        return "Verify live metadata/social fields, admin fields, canonical, robots, and changelog"
    if team == "Tech Team":
        if re.search(r"performance|lcp|inp|cls", text, re.I):
            return "Run PageSpeed/Lighthouse and confirm no visual regressions"
        if re.search(r"redirect|301", text, re.I):
            return "Confirm 301 target, status chain, canonical, sitemap removal, and GSC validation"
        return "QA live URL, page source, sitemap, robots/canonical/indexing state, and templates"
    return "Review in GSC or CMS preview and sign off before implementation"


def infer_task_type(team: str, risk: str, source_name: str, issue: str, text: str) -> str:
    source_l = source_name.lower()
    risk_l = risk.lower()
    issue_l = issue.lower()
    text_l = text.lower()

    if team == "AI Team":
        if any(token in source_l for token in ["metadata_deployment", "metadata_verification", "admin_field_verification"]):
            return "SafeSEO Evidence / Verification"
        if "metadata_approval" in source_l:
            return "SafeSEO Approval / Green Metadata"
        if "safe_seo_working_plan" in source_l:
            return "SafeSEO Plan / Green"
        return "SafeSEO Green Task"

    if team == "SEO Team":
        if "heading_intent" in source_l:
            return "Manual Review / H1 Intent"
        if "metadata_summary" in source_l:
            return "Manual Review / Metadata"
        if "sitemap_action" in source_l and re.search(r"\b(yellow|red)\b", risk_l):
            return "Manual Review / Page Disposition"
        if "sitemap_action" in source_l:
            return "SEO Validation / Sitemap"
        if "owner review" in text_l or re.search(r"\b(pricing|price|deposit|refund|guarantee|testimonial|reviews?)\b", text_l):
            return "Owner Review / Claim Check"
        return "SEO Review / Decision"

    if team == "Tech Team":
        if "schema" in issue_l or "schema" in text_l:
            return "Dev Task / Schema"
        if re.search(r"performance|lcp|inp|cls|cache|cdn|asset|javascript|css", text_l):
            return "Dev Task / Performance"
        if re.search(r"redirect|301|delete|remove|noindex|canonical|robots|sitemap|slug", text_l):
            return "Dev Task / Redirect or Indexing"
        if re.search(r"dev|demo|staging|leftover|placeholder|footer|navigation|menu", text_l):
            return "Dev Task / Cleanup"
        return "Dev Task"

    return "Task"


def infer_workflow_status(team: str, risk: str, source_name: str, source_status: str) -> str:
    source_l = source_name.lower()
    status_l = source_status.lower()
    risk_l = risk.lower()

    if team == "AI Team":
        if any(token in source_l for token in ["metadata_deployment", "metadata_verification", "admin_field_verification"]):
            if any(token in status_l for token in ["saved", "yes", "checked", "completed"]):
                return "SafeSEO Completed / Evidence"
        if "metadata_approval" in source_l:
            return "Needs Approval"
        if "safe_seo_working_plan" in source_l:
            if "completed" in status_l:
                return "SafeSEO Completed / Evidence"
            return "Ready for SafeSEO Approval"
        return "Ready for SafeSEO Approval"

    if team == "SEO Team":
        if "green audit" in risk_l:
            return "Needs Validation"
        return "Manual Review"

    if team == "Tech Team":
        return "Not Started"

    return "Not Started"


def infer_issue(row: Dict[str, str], source_name: str) -> str:
    explicit = get(row, "Issue")
    if explicit:
        return explicit

    source_l = source_name.lower()
    if "heading_intent" in source_l:
        current_h1 = get(row, "Current H1")
        if current_h1.lower().startswith("unknown"):
            return "H1 missing from crawl; verify heading and page intent"
        return "H1/search intent alignment review"
    if "sitemap_action" in source_l:
        action = get(row, "Sitemap action")
        if re.search(r"\b(remove|exclude|delete)\b", action, re.I):
            return "Sitemap cleanup decision"
        return "Sitemap inclusion and indexability validation"
    if "metadata_summary" in source_l:
        return "Metadata summary review"
    if "metadata_approval" in source_l:
        field = get(row, "Field")
        return f"Approved metadata field: {field}" if field else "Approved metadata field"
    if "metadata_deployment" in source_l:
        field = get(row, "Field")
        return f"Metadata deployment log: {field}" if field else "Metadata deployment log"
    if "metadata_verification" in source_l or "admin_field_verification" in source_l:
        field = get(row, "Field")
        return f"Metadata verification log: {field}" if field else "Metadata verification log"
    if "safe_seo_working_plan" in source_l:
        return get(row, "Action") or "Safe SEO working-plan item"

    issue = get(
        row,
        "Link or issue",
        "Type",
        "Area",
        "Action",
        "Field",
        "Audit flags",
    )
    return issue or "SEO audit action"


def infer_evidence(row: Dict[str, str], source_name: str) -> str:
    explicit = get(row, "Evidence", "Found in", "Reason", "Notes", "HTTP status", "Audit flags")
    if explicit:
        return explicit

    source_l = source_name.lower()
    if "heading_intent" in source_l:
        pieces = []
        current_h1 = get(row, "Current H1")
        intent = get(row, "Recommended primary intent")
        if current_h1:
            pieces.append(f"Current H1: {current_h1}")
        if intent:
            pieces.append(f"Recommended intent: {intent}")
        return "; ".join(pieces)
    if "sitemap_action" in source_l:
        action = get(row, "Sitemap action")
        if action:
            return f"Sitemap action: {action}"
    if "metadata_summary" in source_l:
        title_chars = get(row, "Title chars")
        desc_chars = get(row, "Description chars")
        keyphrase = get(row, "Focus keyphrase")
        pieces = []
        if title_chars:
            pieces.append(f"Title chars: {title_chars}")
        if desc_chars:
            pieces.append(f"Description chars: {desc_chars}")
        if keyphrase:
            pieces.append(f"Focus keyphrase: {keyphrase}")
        return "; ".join(pieces)
    return ""


def infer_current_value(row: Dict[str, str], source_name: str) -> str:
    source_l = source_name.lower()
    if "heading_intent" in source_l:
        return get(row, "Current H1")
    if "metadata_summary" in source_l:
        title = get(row, "Proposed SEO title")
        description = get(row, "Proposed meta description")
        keyphrase = get(row, "Focus keyphrase")
        pieces = []
        if title:
            pieces.append(f"Proposed title: {title}")
        if description:
            pieces.append(f"Proposed meta: {description}")
        if keyphrase:
            pieces.append(f"Focus keyphrase: {keyphrase}")
        return "; ".join(pieces)
    return get(row, "Current value", "Old value", "Current SEO title", "Current meta description", "Current H1", "Live title")


def infer_recommended_action(row: Dict[str, str], source_name: str) -> str:
    source_l = source_name.lower()
    if "metadata_summary" in source_l:
        return "Review proposed SEO title, meta description, and focus keyphrase for approval/signoff"
    if "metadata_verification" in source_l or "admin_field_verification" in source_l:
        return "Keep verification row as evidence; recheck if metadata changes are edited again"
    if "safe_seo_working_plan" in source_l:
        action = get(row, "Action")
        notes = get(row, "Notes")
        if notes:
            return notes
        if action:
            return f"Review Safe SEO working-plan item: {action}"
    return get(
        row,
        "Recommended action",
        "Recommendation",
        "Proposed value",
        "New value",
        "Expected value",
        "Recommended validation",
        "Sitemap action",
    )


def normalize(row: Dict[str, str], source: Path) -> Dict[str, str]:
    source_name = source.name
    risk = infer_risk(row, source_name)
    team = infer_team(row, source_name, risk)
    text = joined(row, source_name)
    status = get(row, "Status", "Match", "Title match", "Description match")

    issue = infer_issue(row, source_name)
    task_type = infer_task_type(team, risk, source_name, issue, text)
    workflow_status = infer_workflow_status(team, risk, source_name, status)

    return {
        "Task ID": "",
        "Team": team,
        "Task Type": task_type,
        "Workflow Status": workflow_status,
        "Assigned To": "",
        "Due Date": "",
        "Last Updated": "",
        "URL": get(row, "URL", "Final URL"),
        "Page/Location": get(row, "Page", "Location/page", "Area", "WP page ID"),
        "Issue": issue,
        "Evidence": infer_evidence(row, source_name),
        "Current Value": infer_current_value(row, source_name),
        "Recommended Action": infer_recommended_action(row, source_name),
        "SafeSEO Risk Tier": risk,
        "Approval Gate": get(row, "Approval Gate", "Approval needed") or infer_approval(team, risk, status),
        "Implementation Surface": get(row, "Implementation Surface") or infer_surface(team, text),
        "Verification": get(row, "Verification", "Recommended validation") or infer_verification(team, text),
        "Rollback": get(row, "Rollback", "Rollback note") or "Record current value/state before implementation; restore if validation fails",
        "Priority": get(row, "Priority") or ("High" if team == "Tech Team" and (re.search(r"\bred\b", risk.lower()) or "high" in text.lower()) else "Medium"),
        "Completion Proof": "",
        "Review Status": "",
        "Reviewer": "",
        "Notes": "",
        "Source Status": status or get(row, "Approval needed") or "Open",
        "Source File": source_name,
    }


def read_csv(path: Path) -> Iterable[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            if any(clean(value) for value in row.values()):
                yield row


def write_csv(path: Path, rows: List[Dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def write_xlsx(path: Path, rows: List[Dict[str, str]]) -> bool:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
    except Exception:
        return False

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Handoff"
    sheet.append(FIELDS)

    header_fill = PatternFill("solid", fgColor="D9EAF7")
    for cell in sheet[1]:
        cell.font = Font(bold=True)
        cell.fill = header_fill

    for row in rows:
        sheet.append([row.get(field, "") for field in FIELDS])

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    widths = {
        "A": 16,
        "B": 14,
        "C": 30,
        "D": 24,
        "E": 18,
        "F": 16,
        "G": 18,
        "H": 44,
        "I": 28,
        "J": 34,
        "K": 44,
        "L": 42,
        "M": 48,
        "N": 28,
        "O": 38,
        "P": 32,
        "Q": 44,
        "R": 44,
        "S": 12,
        "T": 28,
        "U": 18,
        "V": 18,
        "W": 32,
        "X": 20,
        "Y": 30,
    }
    for col, width in widths.items():
        sheet.column_dimensions[col].width = width
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            alignment = copy(cell.alignment)
            alignment.wrap_text = True
            alignment.vertical = "top"
            cell.alignment = alignment

    workbook.save(path)
    return True


def team_slug(team: str) -> str:
    return team.lower().replace(" ", "_")


def task_stem(site: str, team: str) -> str:
    if team == "Tech Team":
        return f"{site}_tech_team_tasks"
    if team == "SEO Team":
        return f"{site}_seo_team_tasks"
    if team == "AI Team":
        return f"{site}_ai_tasks_for_safeseo"
    return f"{site}_{team_slug(team)}_tasks"


def assign_task_ids(team: str, rows: List[Dict[str, str]]) -> None:
    prefix = {"Tech Team": "TECH", "SEO Team": "SEO", "AI Team": "AI"}.get(team, "TASK")
    for index, row in enumerate(rows, 1):
        row["Task ID"] = f"{prefix}-{index:03d}"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", required=True, help="Site slug used in output filenames, e.g. exampleco")
    parser.add_argument("--out-dir", required=True, type=Path, help="Directory for generated team task files")
    parser.add_argument("inputs", nargs="+", type=Path, help="Input audit/action CSV files")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    grouped: Dict[str, List[Dict[str, str]]] = {
        "Tech Team": [],
        "SEO Team": [],
        "AI Team": [],
    }

    for input_path in args.inputs:
        for raw in read_csv(input_path):
            row = normalize(raw, input_path)
            grouped.setdefault(row["Team"], []).append(row)

    xlsx_available = True
    summary_rows: List[Dict[str, str]] = []
    for team, rows in grouped.items():
        assign_task_ids(team, rows)
        task_csv_path = args.out_dir / f"{task_stem(args.site, team)}.csv"
        task_xlsx_path = args.out_dir / f"{task_stem(args.site, team)}.xlsx"
        write_csv(task_csv_path, rows)
        xlsx_available = write_xlsx(task_xlsx_path, rows) and xlsx_available
        risk_counts = Counter(row["SafeSEO Risk Tier"] for row in rows)
        summary_rows.append(
            {
                "Team": team,
                "Rows": str(len(rows)),
                "Task CSV": str(task_csv_path),
                "Task XLSX": str(task_xlsx_path) if task_xlsx_path.exists() else "",
                "Top Risk Tiers": "; ".join(f"{risk}: {count}" for risk, count in risk_counts.most_common(5)),
            }
        )

    summary_path = args.out_dir / f"{args.site}_team_summary.csv"
    with summary_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["Team", "Rows", "Task CSV", "Task XLSX", "Top Risk Tiers"])
        writer.writeheader()
        writer.writerows(summary_rows)

    if not xlsx_available:
        print("Generated CSV files. XLSX export skipped because openpyxl is unavailable.")
    print(f"Wrote team task trackers to {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
