import json
import re
import sys
from pathlib import Path
from src.agent import Agent


CASES = [
    {
        "id": "rag_01",
        "question": "Кто преподаёт курс Python для анализа данных?",
        "pattern": r"ольга\s+северина"
    },
    {
        "id": "rag_02",
        "question": "Кто преподаёт курс Docker и Kubernetes?",
        "pattern": r"глеб\s+романов"
    },
    {
        "id": "rag_03",
        "question": "Сколько стоит курс LLM-инженерия?",
        "pattern": r"9[\s.,]*900"
    },
    {
        "id": "rag_04",
        "question": "В какой срок после оформления возврата деньги поступают на карту?",
        "pattern": r"5\s*[-–—]\s*10\s*рабоч"
    }
]


def main():
    stage = sys.argv[1] if len(sys.argv) > 1 else "before"
    results = []

    for case in CASES:
        for run in range(1, 4):
            agent = Agent()

            answer = agent.ask(case["question"])

            passed = bool(re.search(
                case["pattern"],
                answer,
                re.IGNORECASE
            ))

            record = {
                "case_id": case["id"],
                "run": run,
                "question": case["question"],
                "answer": answer,
                "passed": passed,
                **agent.stats
            }

            results.append(record)

            print(
                case["id"],
                f"run={run}",
                "PASS" if passed else "FAIL",
                flush=True
            )

    successes = sum(r["passed"] for r in results)

    summary = {
        "stage": stage,
        "runs": len(results),
        "successes": successes,
        "success_rate": successes / len(results),
        "avg_tokens": sum(
            r["total_tokens"] for r in results
        ) / len(results),
        "avg_seconds": sum(
            r["seconds"] for r in results
        ) / len(results)
    }

    output = {
        "summary": summary,
        "results": results
    }

    path = Path(f"evals/results/rag_{stage}.json")
    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("\nИтог:")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
