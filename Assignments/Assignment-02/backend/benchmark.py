import csv
import json
import time

import httpx
from models import AIResponse

API_URL = "http://127.0.0.1:8000/generate/stream"
PROVIDERS = ["gemini", "ollama"]
RUNS_PER_TASK = 3

TASKS = {
    "T1": "Explain AI agents and how they work.",
    "T2": (
        "Explain the difference between supervised and "
        "unsupervised machine learning, with examples."
    ),
    "T3": (
        "Explain how an AI agent can use tools to plan and "
        "execute a multi-step task. Include an example."
    ),
}


def run_benchmark(provider, task_id, prompt):
    start_time = time.perf_counter()
    success = False
    valid_json = False
    retries = 0
    validation_failures = 0
    error_message = ""

    try:
        with httpx.stream(
            "POST",
            API_URL,
            json={"prompt": prompt, "provider": provider},
            timeout=300.0,
        ) as response:

            response.raise_for_status()
            current_event = None

            for line in response.iter_lines():
                if line.startswith("event:"):
                    current_event = line[6:].strip()

                elif line.startswith("data:"):
                    data = json.loads(line[5:].strip())

                    if current_event == "retry":
                        retries += 1
                    elif current_event == "validation_failed":
                        validation_failures += 1

                    elif current_event == "complete":
                        success = True
                        valid_json = True

                        # Independently chvalidate the completed response.
                        AIResponse.model_validate(data)

                    elif current_event == "error":
                        error_message = str(data)

        latency = time.perf_counter() - start_time

    except (httpx.HTTPError, json.JSONDecodeError, KeyError, ValueError) as error:
        latency = time.perf_counter() - start_time
        error_message = str(error)

    return {
        "provider": provider,
        "task": task_id,
        "success": success,
        "valid_json": valid_json,
        "latency_seconds": round(latency, 2),
        "retries": retries,
        "error": error_message,
        "validation_failures": validation_failures
    }


def main():
    results = []

    for task_id, prompt in TASKS.items():
        for provider in PROVIDERS:
            for run_number in range(1, RUNS_PER_TASK + 1):
                print(
                    f"\n{provider.upper()} | {task_id} | "
                    f"Run {run_number}/{RUNS_PER_TASK}"
                )

                result = run_benchmark(provider, task_id, prompt)
                results.append(result)

                print(
                    f"Success: {result['success']} | "
                    f"Valid JSON: {result['valid_json']} | "
                    f"Latency: {result['latency_seconds']}s | "
                    f"Retries: {result['retries']}"
                )

                if result["error"]:
                    print("Error:", result["error"])

    with open("benchmark-results.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    print("\nBenchmark completed.")
    print("Results saved to benchmark-results.csv")


if __name__ == "__main__":
    main()
