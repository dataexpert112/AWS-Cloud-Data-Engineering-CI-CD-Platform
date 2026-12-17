from pathlib import Path
import re


def test_required_terraform_inputs_exist():
    assert Path("terraform/main.tf").exists()
    assert Path("terraform/variables.tf").exists()
    assert Path("terraform/providers.tf").exists()
    assert Path("terraform/versions.tf").exists()


def test_no_hardcoded_account_ids():
    for path in Path("terraform").rglob("*"):
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            assert not re.search(r"\b\d{12}\b", text)
