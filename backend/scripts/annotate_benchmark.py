import json
from pathlib import Path

DATASET = Path("data/evaluation/benchmark_dataset.json")


def read_multiline(prompt):
    print(prompt)
    print("Enter one item per line. Press Enter on an empty line to finish.")
    values = []
    while True:
        value = input("> ").strip()
        if not value:
            break
        values.append(value)
    return values


def annotate():
    dataset = json.loads(DATASET.read_text(encoding="utf-8"))
    cases = dataset["benchmark_cases"]

    print("\nSYNTHORA — BENCHMARK ANNOTATION")
    print("=" * 40)

    for case in cases:
        print(
            f'{case["case_id"]}: {case["question"]} '
            f'[{case["annotations_status"]}]'
        )

    case_id = input("\nEnter case ID to annotate: ").strip()
    case = next((c for c in cases if c["case_id"] == case_id), None)

    if case is None:
        print("ERROR: Benchmark case not found.")
        return

    print("\nQuestion:", case["question"])

    urls = read_multiline("\nEnter relevant source URLs:")
    if not urls or any(not u.startswith(("https://", "http://")) for u in urls):
        print("ERROR: Enter at least one valid HTTP/HTTPS source URL.")
        return

    print("\nEnter the human-reviewed reference answer.")
    answer_lines = read_multiline("Reference answer:")
    answer = "\n".join(answer_lines).strip()

    if not answer:
        print("ERROR: Reference answer cannot be empty.")
        return

    claims = read_multiline("\nEnter individual factual reference claims:")
    if not claims:
        print("ERROR: At least one reference claim is required.")
        return

    mappings = []
    print("\nMap each claim to supporting source numbers.")
    for index, claim in enumerate(claims, start=1):
        print(f"\nClaim {index}: {claim}")
        print("Available sources:")
        for source_index, url in enumerate(urls, start=1):
            print(f"  {source_index}. {url}")

        selected = input("Supporting source numbers (comma-separated): ").strip()

        try:
            source_numbers = [
                int(value.strip()) for value in selected.split(",")
            ]
            if not source_numbers or any(
                number < 1 or number > len(urls)
                for number in source_numbers
            ):
                raise ValueError
        except ValueError:
            print("ERROR: Invalid source numbers. Annotation cancelled.")
            return

        mappings.append({
            "claim_id": f"{case_id}-CLAIM-{index:02d}",
            "claim": claim,
            "supporting_source_urls": [
                urls[number - 1] for number in source_numbers
            ]
        })

    print("\nReview the annotations before completing this case.")
    print("A human reviewer must verify the sources, answer and mappings.")
    confirmation = input("Type VERIFIED to mark this case complete: ").strip()

    case["relevant_source_urls"] = urls
    case["reference_answer"] = answer
    case["reference_claims"] = [
        {
            "claim_id": f"{case_id}-CLAIM-{index:02d}",
            "claim": claim
        }
        for index, claim in enumerate(claims, start=1)
    ]
    case["claim_evidence_pairs"] = mappings
    case["annotations_status"] = (
        "complete" if confirmation == "VERIFIED" else "pending"
    )

    DATASET.write_text(
        json.dumps(dataset, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

    print(f"\n{case_id} saved.")
    print("Annotation status:", case["annotations_status"])


if __name__ == "__main__":
    annotate()
