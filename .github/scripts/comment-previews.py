"""Link the published revision once on each still-open PR."""

import json
import os
import subprocess
from urllib.parse import urlsplit


def api(endpoint, *args):
    raw = subprocess.check_output(["gh", "api", endpoint, *args])
    return json.loads(raw)


repo = os.environ["GITHUB_REPOSITORY"]
base = os.environ["PAGE_URL"].rstrip("/")
if urlsplit(base).scheme != "https":
    raise ValueError("Expected an HTTPS GitHub Pages deployment URL")

marker = "<!-- volleyball-pages-preview -->"
for preview in json.loads(os.environ["PREVIEWS"]):
    number, sha = preview["number"], preview["sha"]
    pr = api(f"repos/{repo}/pulls/{number}")
    if pr["state"] != "open" or pr["head"]["sha"] != sha:
        continue
    endpoint = f"repos/{repo}/issues/{number}/comments"
    pages = api(f"{endpoint}?per_page=100", "--paginate", "--slurp")
    existing = next(
        (
            comment for page in pages for comment in page
            if comment["user"]["login"] == "github-actions[bot]" and marker in comment["body"]
        ),
        None,
    )
    body = f"{marker}\n[Preview deste PR]({base}/preview/pr-{number}/) · commit `{sha[:7]}`"
    if existing is None:
        api(endpoint, "--method", "POST", "-f", f"body={body}")
    elif existing["body"] != body:
        api(f"repos/{repo}/issues/comments/{existing['id']}", "--method", "PATCH", "-f", f"body={body}")
