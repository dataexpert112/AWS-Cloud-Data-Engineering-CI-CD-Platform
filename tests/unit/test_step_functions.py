import json
from pathlib import Path


def test_state_machine_is_valid_json():
    definition = json.loads(Path("step_functions/definitions/pipeline.asl.json").read_text())
    assert definition["StartAt"] == "ValidateSource"
    assert "GoldAnalytics" in definition["States"]
    assert "FailureNotification" in definition["States"]
