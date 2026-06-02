import json
from pathlib import Path

BUSINESS_REQUIREMENTS_PATH = Path("business_requirements.md")
REPORT_PATH = Path("report.json")


def load_business_requirements(path: Path):
    if not path.exists():
        return "No business requirements document found."
    return path.read_text(encoding="utf-8").strip()


def load_report(path: Path):
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def summarize_failures(report):
    if report is None:
        return "No report available. Run behave with the JSON formatter to create report.json."

    failures = []
    for feature in report:
        for element in feature.get("elements", []):
            for step in element.get("steps", []):
                if step.get("result", {}).get("status") == "failed":
                    failures.append({
                        "scenario": element.get("name"),
                        "step": step.get("name"),
                        "error_message": step.get("result", {}).get("error_message", "")
                    })
    if not failures:
        return "No failing steps found in the report."
    lines = ["Detected failing steps:"]
    for failure in failures:
        lines.append(f"- Scenario: {failure['scenario']}")
        lines.append(f"  Step: {failure['step']}")
        lines.append(f"  Error: {failure['error_message'].strip().replace('\n', ' ')}")
    return "\n".join(lines)


def create_agent_prompt(requirements, report_summary):
    return (
        "Business requirements:\n" + requirements + "\n\n"
        "Test report summary:\n" + report_summary + "\n\n"
        "Please review the failed scenario(s) and suggest the most likely code fix required to satisfy the requirements. "
        "If no code fix is needed, explain why."
    )


if __name__ == "__main__":
    requirements = load_business_requirements(BUSINESS_REQUIREMENTS_PATH)
    report = load_report(REPORT_PATH)
    summary = summarize_failures(report)
    prompt = create_agent_prompt(requirements, summary)
    print(prompt)
