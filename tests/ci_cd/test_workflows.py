from pathlib import Path
import yaml


def test_workflows_are_valid_yaml():
    workflows = list(Path(".github/workflows").glob("*.yml")) if Path(".github/workflows").exists() else []
    assert workflows
    for workflow in workflows:
        yaml.safe_load(workflow.read_text())
