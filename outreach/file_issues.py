#!/usr/bin/env python3
"""Group verification/*/ISSUE_*.md by target GitHub repo and file ONE consolidated issue per repo.
usage: file_issues.py [--dry] [--only owner/repo]"""
import glob, os, re, subprocess, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = "https://frostbyrne.github.io/growth-zscore-audit/"
REPO = "https://github.com/Frostbyrne/growth-zscore-audit"
SKIP_HOSTS = ("atlassian.net", "git.sc.uni-leipzig.de")
groups = {}
for p in sorted(glob.glob(os.path.join(ROOT, "verification/*/ISSUE_*.md"))):
    txt = open(p).read()
    impl = p.split("/")[-2]
    m = re.search(r"^\**\s*(?:#\s*)?(?:Draft[^\n]*\n)?", txt)
    tm = re.search(r"^\**Title\**:?\**\s*(.+)$", txt, re.M)
    gm = re.search(r"github\.com/([\w.-]+)/([\w.-]+?)(?:/issues|\.git|\s|\)|$)", txt.split("\n\n")[0] + "\n" + "\n".join(txt.splitlines()[:8]))
    head = "\n".join(txt.splitlines()[:8])
    if any(h in head for h in SKIP_HOSTS) or "issues are disabled" in head.lower() or not tm or not gm:
        print(f"SKIP (non-GitHub/disabled): {p}", file=sys.stderr); continue
    repo = f"{gm.group(1)}/{gm.group(2)}"
    body = [l for l in txt.splitlines() if not re.match(r"^\s*(#\s*DRAFT|#\s*Draft|\**Target\**|\**File at\**|\**Title\**|Target:|Title:)", l, re.I)]
    body = "\n".join(body).strip()
    body = re.sub(r"^---\s*\n", "", body).strip()
    groups.setdefault(repo, []).append({"impl": impl, "path": p, "title": tm.group(1).strip().strip("*").strip(), "body": body})
dry = "--dry" in sys.argv
only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
log = []
for repo, items in groups.items():
    if only and repo != only: continue
    main, rest = items[0], items[1:]
    title = main["title"]
    parts = [main["body"]]
    if rest:
        parts.append("\n---\n### Related findings in the same package\nWe've grouped these here so you get one notification. Happy to split them into separate issues if you prefer.\n")
        for r in rest:
            parts.append(f"<details><summary><b>{r['title']}</b></summary>\n\n{r['body']}\n\n</details>\n")
    impl = main["impl"]
    parts.append(f"\n---\n*Found during an independent, reproducible audit of 30 open-source WHO Child Growth Standards implementations. Report: {REPORT}. Evidence, repro scripts and source links for this package: {REPO}/blob/main/verification/{impl}/FINDINGS.md. If we've misread the intended usage, please tell us and we'll correct the report.*")
    body = "\n".join(parts)
    if dry:
        print(f"{repo:55s} {len(items)} draft(s)  title: {title[:90]}  body={len(body)}ch"); continue
    r = subprocess.run(["gh", "issue", "create", "-R", repo, "-t", title, "-F", "-"], input=body, text=True, capture_output=True)
    url = r.stdout.strip() or ("ERROR: " + r.stderr.strip()[:200])
    print(repo, url)
    log.append({"repo": repo, "impl": impl, "title": title, "url": url, "drafts": [os.path.relpath(i["path"], ROOT) for i in items]})
if log:
    p = os.path.join(ROOT, "outreach/filed.json")
    old = json.load(open(p)) if os.path.exists(p) else []
    json.dump(old + log, open(p, "w"), indent=1)
