"""Add static previews for currently open, same-repository PR heads to a Pages build."""

import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile


def pages(endpoint):
    raw = subprocess.check_output(["gh", "api", "--paginate", "--slurp", endpoint])
    return json.loads(raw)


def open_heads(repo):
    return {
        pr["number"]: pr["head"]["sha"]
        for page in pages(f"repos/{repo}/pulls?state=open&base=main&per_page=100")
        for pr in page
        if (pr["head"]["repo"] or {}).get("full_name") == repo
        and isinstance(pr["number"], int)
        and pr["number"] > 0
        and re.fullmatch("[a-f0-9]{40}", pr["head"]["sha"])
    }


def extract_preview(archive, target):
    """Treat a cross-workflow artifact as data, never as executable build input."""
    with zipfile.ZipFile(archive) as bundle:
        entries = bundle.infolist()
        if len(entries) > 5000 or sum(item.file_size for item in entries) > 64 * 1024**2:
            raise ValueError("Preview artifact exceeds limits")
        for item in entries:
            path = PurePosixPath(item.filename)
            mode = stat.S_IFMT(item.external_attr >> 16)
            if (
                not path.parts
                or path.is_absolute()
                or ".." in path.parts
                or "\\" in item.filename
                or mode not in (0, stat.S_IFREG, stat.S_IFDIR)
                or any(part.startswith(".") for part in path.parts)
            ):
                raise ValueError("Unexpected path or file type in preview artifact")
        bundle.extractall(target)
    if not (target / "index.html").is_file():
        raise ValueError("Preview has no entry page")


def find_artifact(repo, number, sha):
    endpoint = f"repos/{repo}/actions/runs"
    for page in pages(f"{endpoint}?event=pull_request&status=success&head_sha={sha}&per_page=100"):
        for run in page["workflow_runs"]:
            # PR associations may be absent from workflow-run metadata. Only a
            # matching named artifact from this workflow and exact head is accepted.
            if (
                (run.get("head_repository") or {}).get("full_name") != repo
                or run["head_sha"] != sha
                or run.get("path", "").split("@", 1)[0] != ".github/workflows/pr-preview.yml"
            ):
                continue
            for artifacts in pages(f"repos/{repo}/actions/runs/{run['id']}/artifacts?per_page=100"):
                for artifact in artifacts["artifacts"]:
                    if artifact["name"] == f"preview-pr-{number}" and not artifact["expired"]:
                        return artifact["id"]
    return None


def assemble(repo, dist):
    # Never carry over a previous deployment's preview directory.
    root = dist / "preview"
    if root.exists():
        raise ValueError("Production uses the reserved preview directory")
    ready = []
    for number, sha in open_heads(repo).items():
        artifact = find_artifact(repo, number, sha)
        if artifact is None:
            continue
        with tempfile.TemporaryDirectory() as local:
            local = Path(local)
            archive = local / "preview.zip"
            try:
                with archive.open("wb") as output:
                    subprocess.run(
                        ["gh", "api", f"repos/{repo}/actions/artifacts/{artifact}/zip"],
                        stdout=output,
                        check=True,
                    )
                if archive.stat().st_size > 64 * 1024**2:
                    raise ValueError("Preview ZIP exceeds download limit")
                extract_preview(archive, local / "site")
            except (subprocess.CalledProcessError, zipfile.BadZipFile, ValueError) as error:
                print(f"::warning::Skipping preview #{number}: {error}")
                continue
            root.mkdir(exist_ok=True)
            shutil.move(local / "site", root / f"pr-{number}")
            ready.append({"number": number, "sha": sha})
    # The build could have raced with a close or a new commit.
    current = open_heads(repo) if ready else {}
    published = []
    for preview in ready:
        number = preview["number"]
        if current.get(number) == preview["sha"]:
            published.append(preview)
        else:
            shutil.rmtree(root / f"pr-{number}")
    return published


if __name__ == "__main__":
    previews = assemble(os.environ["GITHUB_REPOSITORY"], Path(sys.argv[1]))
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as outputs:
        outputs.write(f"previews={json.dumps(previews, separators=(',', ':'))}\n")
