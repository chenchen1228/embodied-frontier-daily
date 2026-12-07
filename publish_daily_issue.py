#!/usr/bin/env python3
"""Validate and publish a daily Embodied Frontier issue to GitHub Pages docs/."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

VALID_CATEGORIES = {"公司动态", "论文研究", "人物观点"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def validate_issue(issue: dict) -> dict:
    if not isinstance(issue, dict) or not DATE_RE.match(str(issue.get("date", ""))):
        raise ValueError("Invalid issue date (expected YYYY-MM-DD)")
    items = issue.get("items")
    if not isinstance(items, list) or len(items) > 40:
        raise ValueError("issue.items must be a list of at most 40 entries")
    for k in ("checkedAt", "headline", "deck", "notes"):
        if not isinstance(issue.get(k), str):
            raise ValueError(f"Missing or non-string issue.{k}")
    if "questions" in issue and (
        not isinstance(issue["questions"], list)
        or any(not isinstance(q, str) for q in issue["questions"])
    ):
        raise ValueError("issue.questions must be a list of strings")

    seen_ids: set[str] = set()
    for x in items:
        if not isinstance(x, dict):
            raise ValueError("Each item must be an object")
        for k in ("id", "category", "title", "published", "source", "url", "summary", "why", "limit", "scope"):
            if not isinstance(x.get(k), str):
                raise ValueError(f"Missing or non-string item.{k}")
        if x["category"] not in VALID_CATEGORIES:
            raise ValueError(f"Invalid category: {x['category']}")
        if not x["url"].startswith("https://"):
            raise ValueError(f"Item url must start with https://: {x['url']}")
        if not isinstance(x.get("tags"), list) or any(not isinstance(t, str) for t in x["tags"]):
            raise ValueError("item.tags must be a list of strings")
        if x["id"] in seen_ids:
            raise ValueError(f"Duplicate item id: {x['id']}")
        seen_ids.add(x["id"])

        if "research" in x and x["research"] is not None:
            r = x["research"]
            if not isinstance(r, dict):
                raise ValueError("item.research must be an object")
            for k in ("problem", "method", "evidence", "caveats", "sourceUrl", "sourceKind", "reviewedAt"):
                if not isinstance(r.get(k), str) or len(r[k]) > 5000:
                    raise ValueError(f"Invalid research.{k}")
            if not r["sourceUrl"].startswith("https://"):
                raise ValueError(f"Invalid research.sourceUrl: {r['sourceUrl']}")
            if "metrics" in r and r["metrics"] is not None:
                if not isinstance(r["metrics"], list) or len(r["metrics"]) > 8:
                    raise ValueError("research.metrics must be a list of at most 8 items")
                for m in r["metrics"]:
                    if not isinstance(m, dict) or any(not isinstance(m.get(k), str) for k in ("label", "value", "note")):
                        raise ValueError("Invalid research.metrics entry")
    return issue


def validate_docs(docs_dir: Path) -> dict:
    data_path = docs_dir / "data.json"
    data = json.loads(data_path.read_text(encoding="utf-8"))
    issues = data.get("issues", [])
    if not isinstance(issues, list) or not issues:
        raise RuntimeError("docs/data.json has no issues")
    dates = []
    for issue in issues:
        validate_issue(issue)
        dates.append(issue["date"])
    if len(dates) != len(set(dates)):
        raise RuntimeError("Duplicate issue dates in docs/data.json")
    return {
        "issues_count": len(issues),
        "latest_date": issues[0]["date"],
        "earliest_date": issues[-1]["date"],
        "schedule": data.get("schedule"),
    }


def merge_issue(docs_dir: Path, issue: dict) -> dict:
    validate_issue(issue)
    data_path = docs_dir / "data.json"
    issues_dir = docs_dir / "issues"
    issues_dir.mkdir(parents=True, exist_ok=True)

    data = json.loads(data_path.read_text(encoding="utf-8"))
    prior_dates = {x["date"] for x in data.get("issues", [])}
    rows = [x for x in data.get("issues", []) if x["date"] != issue["date"]]
    rows.append(issue)
    rows.sort(key=lambda x: x["date"], reverse=True)

    new_dates = {x["date"] for x in rows}
    if not prior_dates.issubset(new_dates):
        raise RuntimeError("Refusing write: existing historical dates would be dropped")

    data["issues"] = rows
    data_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (issues_dir / f"{issue['date']}.json").write_text(
        json.dumps(issue, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return {
        "saved_date": issue["date"],
        "item_count": len(issue["items"]),
        "total_issues": len(rows),
    }


def git_push(repo_dir: Path, date_str: str) -> None:
    subprocess.run(["git", "-C", str(repo_dir), "add", "docs"], check=True)
    status = subprocess.check_output(
        ["git", "-C", str(repo_dir), "status", "--porcelain", "--", "docs"],
        text=True,
    ).strip()
    if not status:
        print("No changes in docs/ to commit.")
        return
    subprocess.run(
        ["git", "-C", str(repo_dir), "commit", "-m", f"Publish embodied frontier daily {date_str}"],
        check=True,
    )
    subprocess.run(["git", "-C", str(repo_dir), "push", "origin", "main"], check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish Embodied Frontier Daily issue to GitHub Pages")
    parser.add_argument("--repo", default=str(Path(__file__).resolve().parent))
    parser.add_argument("--issue", help="Path to single issue JSON file")
    parser.add_argument("--check", action="store_true", help="Validate docs/data.json only")
    parser.add_argument("--push", action="store_true", help="Commit docs/ and push to origin main")
    args = parser.parse_args()

    repo_dir = Path(args.repo).resolve()
    docs_dir = repo_dir / "docs"

    if args.check:
        print(json.dumps(validate_docs(docs_dir), ensure_ascii=False, indent=2))
        return 0

    if not args.issue:
        parser.error("Provide --issue <file.json> or --check")

    issue = json.loads(Path(args.issue).read_text(encoding="utf-8"))
    res = merge_issue(docs_dir, issue)
    verify = validate_docs(docs_dir)
    print(json.dumps({"merged": res, "verified": verify}, ensure_ascii=False, indent=2))

    if args.push:
        git_push(repo_dir, res["saved_date"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
