"""The `hrlwm` command line, on small inputs."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from hrlwm.cli import main


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main(list(argv))
    return code, out.getvalue()


class Cli(unittest.TestCase):
    def test_reasons_list_filters_by_stage(self):
        code, out = run("reasons", "list", "--stage", "quote")
        self.assertEqual(code, 0)
        self.assertEqual(sorted(l.split("\t")[0] for l in out.splitlines()), ["locator_missing", "quote_not_found"])

    def test_labels_validate_flags_an_old_style_case(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "dev.jsonl"
            p.write_text(json.dumps({"id": "X", "label_by": "agent-a", "trang_thai_nhan": "chua_doi_chieu_doc_lap"}) + "\n",
                         encoding="utf-8")
            code, out = run("labels", "validate", str(p))
            self.assertEqual(code, 1)
            self.assertIn("label: missing", out)

    def test_migrate_cases_then_validate(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "dev.jsonl"
            p.write_text(json.dumps({"id": "X", "label_by": "agent-a", "trang_thai_nhan": "chua_doi_chieu_doc_lap"}) + "\n",
                         encoding="utf-8")
            self.assertEqual(run("labels", "migrate-cases", "--dry-run", str(p))[0], 0)
            self.assertIn("trang_thai_nhan", p.read_text(encoding="utf-8"))
            self.assertEqual(run("labels", "migrate-cases", str(p))[0], 0)
            self.assertNotIn("trang_thai_nhan", p.read_text(encoding="utf-8"))
            self.assertEqual(run("labels", "validate", str(p))[0], 0)

    def test_gaps_summary(self):
        from hrlwm.bind.gaps import make_gap, write_gaps
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "gaps-raw.tsv"
            write_gaps(p, [make_gap("blank_line", "a:b:1", "b:1", "")])
            code, out = run("gaps", "summary", str(p))
            self.assertEqual(code, 0)
            self.assertIn("blank_line", out)


if __name__ == "__main__":
    unittest.main()
