from __future__ import annotations

import json

from project_kb_workflows.schema_generation import SCHEMA_MODELS


def test_generated_json_schemas_match_pydantic_models(repo_root):
    schema_dir = repo_root / "schemas" / "generated"

    for filename, model in SCHEMA_MODELS.items():
        expected = model.model_json_schema()
        actual = json.loads((schema_dir / filename).read_text(encoding="utf-8"))
        assert actual == expected, f"{filename} is not in sync with Pydantic model"
