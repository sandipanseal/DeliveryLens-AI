"""Optimize the workflow-diagnosis program against labelled cases.

Usage:
  pip install -r requirements-dspy.txt
  Add OPENAI_API_KEY to .env
  python evals/dspy/optimize_diagnosis.py

DSPy is an offline optimization tool here. The production API keeps a
deterministic baseline so a missing model provider never breaks the runtime.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import dspy
from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")


class WorkflowDiagnosis(dspy.Signature):
    """Classify the dominant workflow bottleneck and recommend one measurable intervention."""

    summary: str = dspy.InputField(desc="JSON delivery-flow metric summary")
    evidence: str = dspy.InputField(desc="Concrete ticket-level evidence")
    category: str = dspy.OutputField(desc="One of review_queue, blocked_work, ci_retries, healthy")
    action: str = dspy.OutputField(desc="One short measurable intervention")


class DiagnoseProgram(dspy.Module):
    def __init__(self) -> None:
        super().__init__()
        self.diagnose = dspy.ChainOfThought(WorkflowDiagnosis)

    def forward(self, summary: str, evidence: str):
        return self.diagnose(summary=summary, evidence=evidence)


def quality_metric(example, prediction, trace=None) -> float:
    category_correct = prediction.category.strip().lower() == example.expected_category
    expected_terms = set(example.expected_action.lower().split())
    predicted_terms = set(prediction.action.lower().split())
    action_overlap = len(expected_terms & predicted_terms) / max(1, len(expected_terms))
    return 0.7 * float(category_correct) + 0.3 * action_overlap


def load_examples() -> list[dspy.Example]:
    path = Path("data/dspy_training_examples.jsonl")
    examples = []
    for line in path.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        examples.append(
            dspy.Example(
                summary=json.dumps(item["summary"], sort_keys=True),
                evidence="\n".join(item["evidence"]),
                expected_category=item["expected_category"],
                expected_action=item["expected_action"],
            ).with_inputs("summary", "evidence")
        )
    return examples


def main() -> None:
    model = os.getenv("DSPY_MODEL", "openai/gpt-4.1-mini")
    dspy.configure(lm=dspy.LM(model))
    trainset = load_examples()
    optimizer = dspy.MIPROv2(metric=quality_metric, auto="light")
    optimized = optimizer.compile(DiagnoseProgram(), trainset=trainset)
    output = Path("evals/dspy/outputs/optimized_diagnosis.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    optimized.save(str(output))
    print(f"Saved optimized DSPy program to {output}")


if __name__ == "__main__":
    main()
