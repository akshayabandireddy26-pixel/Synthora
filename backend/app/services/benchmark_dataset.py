import json
from pathlib import Path

DATASET_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "evaluation"
    / "benchmark_dataset.json"
)

REQUIRED_FIELDS = {
    "case_id",
    "question",
    "relevant_source_urls",
    "reference_answer",
    "reference_claims",
    "claim_evidence_pairs",
    "annotations_status",
}


def load_benchmark_dataset():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Benchmark dataset not found: {DATASET_PATH}"
        )

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, dict):
        raise ValueError("Benchmark dataset must be a JSON object.")

    cases = dataset.get("benchmark_cases")

    if not isinstance(cases, list):
        raise ValueError("benchmark_cases must be a list.")

    return dataset


def validate_benchmark_case(case):
    if not isinstance(case, dict):
        return False, ["Case must be a JSON object."]

    errors = [
        f"Missing field: {field}"
        for field in REQUIRED_FIELDS
        if field not in case
    ]

    if case.get("annotations_status") not in {"pending", "complete"}:
        errors.append("annotations_status must be pending or complete.")

    for field in (
        "relevant_source_urls",
        "reference_claims",
        "claim_evidence_pairs",
    ):
        if field in case and not isinstance(case[field], list):
            errors.append(f"{field} must be a list.")

    for field in ("case_id", "question", "reference_answer"):
        if field in case and not isinstance(case[field], str):
            errors.append(f"{field} must be a string.")

    return len(errors) == 0, errors


def get_evaluable_cases():
    dataset = load_benchmark_dataset()
    evaluable = []

    for case in dataset["benchmark_cases"]:
        valid, errors = validate_benchmark_case(case)

        if valid and case["annotations_status"] == "complete":
            evaluable.append(case)

    return evaluable
