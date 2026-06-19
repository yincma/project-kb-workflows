from __future__ import annotations

from project_kb_workflows.validation import validate_parseability


def test_all_yaml_and_prompt_files_parse(repo_root):
    report = validate_parseability(repo_root)

    assert report.ok, report.errors

