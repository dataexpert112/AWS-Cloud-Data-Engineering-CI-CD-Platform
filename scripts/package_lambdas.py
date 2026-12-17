"""Create Lambda deployment archives for local validation and CI/CD."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]


def package_lambda(name: str) -> None:
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    archive = build / f"{name}.zip"
    source = ROOT / "aws" / "lambda" / name / "handler.py"
    with ZipFile(archive, "w", ZIP_DEFLATED) as package:
        package.write(source, arcname="handler.py")


if __name__ == "__main__":
    for lambda_name in ("ingestion", "validation", "status", "notifications"):
        package_lambda(lambda_name)
