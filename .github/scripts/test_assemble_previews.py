import importlib.util
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

spec = importlib.util.spec_from_file_location(
    "assemble_previews", Path(__file__).with_name("assemble-previews.py")
)
preview = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preview)


def archive_with(name):
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as files:
        files.writestr(name, "<html>preview</html>")
    return archive.getvalue()


class PreviewAssemblyTest(unittest.TestCase):
    def test_closed_and_superseded_revisions_disappear_on_next_deploy(self):
        a, b, c = "a" * 40, "b" * 40, "c" * 40
        with TemporaryDirectory() as local:
            dist = Path(local)
            (dist / "index.html").write_text("production")
            with (
                patch.object(preview, "open_heads", side_effect=[{1: a, 2: b, 3: c}, {2: b, 3: b}]),
                patch.object(preview, "find_artifact", return_value=123),
                patch.object(preview.subprocess, "run",
                             side_effect=lambda _, stdout, **kw: stdout.write(archive_with("index.html"))),
            ):
                result = preview.assemble("owner/repo", dist)
            self.assertEqual(result, [{"number": 2, "sha": b}])
            self.assertEqual((dist / "index.html").read_text(), "production")
            self.assertEqual(sorted(p.name for p in (dist / "preview").iterdir()), ["pr-2"])

    def test_rejects_paths_outside_preview(self):
        with TemporaryDirectory() as local:
            for name in ("../index.html", "/index.html", ".github/index.html", "foo\\index.html"):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    preview.extract_preview(io.BytesIO(archive_with(name)), Path(local) / "preview")

    def test_artifact_requires_matching_head_repository_revision_and_name(self):
        a, b = "a" * 40, "b" * 40
        runs = [{"id": 1, "head_repository": {"full_name": "other/repo"}, "head_sha": a},
                {"id": 2, "head_repository": {"full_name": "owner/repo"}, "head_sha": b},
                {"id": 3, "head_repository": {"full_name": "owner/repo"}, "head_sha": a}]
        for run in runs:
            run["path"] = ".github/workflows/pr-preview.yml"
        runs.insert(0, dict(runs[-1], id=4, path=".github/workflows/other.yml"))
        artifacts = [{"name": "preview-pr-7", "expired": True, "id": 41},
                     {"name": "preview-pr-8", "expired": False, "id": 42},
                     {"name": "preview-pr-7", "expired": False, "id": 43}]
        with patch.object(preview, "pages", side_effect=[[{"workflow_runs": runs}], [{"artifacts": artifacts}]]) as fetch:
            self.assertEqual(preview.find_artifact("owner/repo", 7, a), 43)
            self.assertIn("/runs/3/artifacts", fetch.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
