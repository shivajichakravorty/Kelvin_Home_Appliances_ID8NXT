"""Run the support inbox triage pipeline and write review outputs."""

from pathlib import Path

from src.pipeline import run_pipeline


def main() -> None:
    project_dir = Path(__file__).parent
    result = run_pipeline(project_dir / "data" / "sample_inbox.json", project_dir / "output")
    print(f"Triage results: {result['json_path']}")
    print(f"Review queue: {result['review_path']}")
    print("Counts by action:")
    for action, count in sorted(result["action_counts"].items()):
        print(f"{action}: {count}")
    print("Counts by priority:")
    for priority, count in sorted(result["priority_counts"].items()):
        print(f"{priority}: {count}")


if __name__ == "__main__":
    main()
