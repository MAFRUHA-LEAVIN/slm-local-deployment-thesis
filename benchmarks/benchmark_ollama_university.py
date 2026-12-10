import argparse
import csv
import json
import re
import subprocess
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path


OLLAMA_URL = "http://localhost:39434"

OPTIONS = {
    "temperature": 0,
    "seed": 42,
    "num_predict": 512,
    "num_ctx": 4096,
}


MODELS = [
    {
        "name": "DeepSeek-Coder-7B-Instruct-v1.5",
        "ollama_tag": "hf.co/tensorblock/deepseek-coder-7b-instruct-v1.5-GGUF:Q3_K_M",
    },
    {
        "name": "ReasonFlux-Coder-4B",
        "ollama_tag": "hf.co/Netsnake/ReasonFlux-Coder-4B-Q4_K_M-GGUF:Q4_K_M",
    },
    {
        "name": "CodeQwen1.5-7B-Chat",
        "ollama_tag": "codeqwen:7b",
    },
    {
        "name": "CodeLlama-7B-Instruct",
        "ollama_tag": "codellama:7b-instruct",
    },
    {
        "name": "CodeGemma-1.1-7B-Instruct",
        "ollama_tag": "codegemma:7b-instruct-v1.1-q4_K_M",
    },
    {
        "name": "IQuest-Coder-V1-7B-Instruct",
        "ollama_tag": "hf.co/TheEpTic/IQuest-Coder-V1-7B-Instruct-GGUF:Q4_K_M",
    },
    {
        "name": "DeepHat-V1-7B",
        "ollama_tag": "hf.co/mradermacher/DeepHat-V1-7B-GGUF:Q4_K_M",
    },
    {
        "name": "Granite-4.1-8B",
        "ollama_tag": "granite4.1:8b",
    },
    {
        "name": "Replete-Coder-Llama3-8B",
        "ollama_tag": "hf.co/mradermacher/rombos_Replete-Coder-Llama3-8B-GGUF:Q4_K_M",
    },
    {
        "name": "Seed-Coder-8B-Reasoning",
        "ollama_tag": "hf.co/mradermacher/Seed-Coder-8B-Reasoning-GGUF:Q4_K_M",
    },
    {
        "name": "CodeGeeX4-All-9B",
        "ollama_tag": "hf.co/zai-org/codegeex4-all-9b-GGUF:Q4_K_M",
    },
    {
        "name": "Yi-Coder-9B",
        "ollama_tag": "yi-coder:9b",
    },
]


FIELDNAMES = [
    "timestamp",
    "model",
    "ollama_tag",
    "prompt_id",
    "difficulty",
    "task",
    "prompt",
    "response",
    "status",
    "done_reason",
    "client_wall_time_sec",
    "total_duration_ns",
    "load_duration_ns",
    "prompt_eval_duration_ns",
    "eval_duration_ns",
    "total_duration_sec",
    "load_duration_sec",
    "prompt_eval_duration_sec",
    "generation_duration_sec",
    "prompt_tokens",
    "generated_tokens",
    "prompt_tokens_per_sec",
    "generation_tokens_per_sec",
    "correctness",
    "notes",
]


def request_json(url, payload=None, timeout=900):
    if payload is None:
        request = urllib.request.Request(url)
    else:
        encoded = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=encoded,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def check_ollama():
    print("Checking university Ollama...")

    request = urllib.request.Request(OLLAMA_URL + "/")

    with urllib.request.urlopen(request, timeout=10) as response:
        body = response.read().decode("utf-8")

    if "Ollama is running" not in body:
        print("Warning: unexpected response:", body)
    else:
        print("Ollama is available.")


def load_prompts():
    path = Path(__file__).resolve().parents[1] / "config" / "prompts.json"

    if not path.exists():
        raise FileNotFoundError("prompts.json was not found.")

    with path.open("r", encoding="utf-8") as file:
        prompts = json.load(file)

    if len(prompts) != 6:
        raise ValueError(
            f"Expected 6 prompts, found {len(prompts)}."
        )

    return prompts


def safe_filename(value):
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", value)
    return value.strip("_")


def ns_to_sec(value):
    if value in (None, ""):
        return ""

    return round(value / 1_000_000_000, 6)


def tokens_per_second(token_count, duration_ns):
    if not token_count or not duration_ns:
        return ""

    duration_sec = duration_ns / 1_000_000_000

    if duration_sec <= 0:
        return ""

    return round(token_count / duration_sec, 3)


def stop_model(tag):
    subprocess.run(
        [
            "docker",
            "exec",
            "mafruha-ollama",
            "ollama",
            "stop",
            tag,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )


def run_prompt(model, prompt):
    payload = {
        "model": model["ollama_tag"],
        "prompt": prompt["prompt"],
        "stream": False,
        "options": OPTIONS,
        "keep_alive": 0,
    }

    start = time.perf_counter()

    try:
        raw = request_json(
            OLLAMA_URL + "/api/generate",
            payload=payload,
            timeout=900,
        )

        wall_time = time.perf_counter() - start

        if "error" in raw:
            return {
                "raw": raw,
                "wall_time": wall_time,
                "status": "error",
                "error": raw["error"],
            }

        return {
            "raw": raw,
            "wall_time": wall_time,
            "status": "success",
            "error": "",
        }

    except urllib.error.HTTPError as exc:
        wall_time = time.perf_counter() - start

        try:
            error_text = exc.read().decode("utf-8")
        except Exception:
            error_text = str(exc)

        return {
            "raw": {"http_error": error_text},
            "wall_time": wall_time,
            "status": "error",
            "error": error_text,
        }

    except Exception as exc:
        wall_time = time.perf_counter() - start

        return {
            "raw": {"exception": str(exc)},
            "wall_time": wall_time,
            "status": "error",
            "error": str(exc),
        }


def make_row(model, prompt, result):
    raw = result["raw"]

    if result["status"] == "success":
        total_duration_ns = raw.get("total_duration", "")
        load_duration_ns = raw.get("load_duration", "")
        prompt_eval_duration_ns = raw.get(
            "prompt_eval_duration",
            "",
        )
        eval_duration_ns = raw.get("eval_duration", "")

        prompt_tokens = raw.get("prompt_eval_count", "")
        generated_tokens = raw.get("eval_count", "")

        notes = ""

    else:
        total_duration_ns = ""
        load_duration_ns = ""
        prompt_eval_duration_ns = ""
        eval_duration_ns = ""

        prompt_tokens = ""
        generated_tokens = ""

        notes = result["error"]

    return {
        "timestamp": datetime.now().isoformat(),
        "model": model["name"],
        "ollama_tag": model["ollama_tag"],
        "prompt_id": prompt["id"],
        "difficulty": prompt["difficulty"],
        "task": prompt["task"],
        "prompt": prompt["prompt"],
        "response": raw.get("response", ""),
        "status": result["status"],
        "done_reason": raw.get("done_reason", ""),
        "client_wall_time_sec": round(
            result["wall_time"],
            6,
        ),
        "total_duration_ns": total_duration_ns,
        "load_duration_ns": load_duration_ns,
        "prompt_eval_duration_ns": prompt_eval_duration_ns,
        "eval_duration_ns": eval_duration_ns,
        "total_duration_sec": ns_to_sec(
            total_duration_ns
        ),
        "load_duration_sec": ns_to_sec(
            load_duration_ns
        ),
        "prompt_eval_duration_sec": ns_to_sec(
            prompt_eval_duration_ns
        ),
        "generation_duration_sec": ns_to_sec(
            eval_duration_ns
        ),
        "prompt_tokens": prompt_tokens,
        "generated_tokens": generated_tokens,
        "prompt_tokens_per_sec": tokens_per_second(
            prompt_tokens,
            prompt_eval_duration_ns,
        ),
        "generation_tokens_per_sec": tokens_per_second(
            generated_tokens,
            eval_duration_ns,
        ),
        "correctness": "",
        "notes": notes,
    }


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Run first model and first prompt only.",
    )

    args = parser.parse_args()

    check_ollama()
    prompts = load_prompts()

    models = MODELS

    if args.smoke:
        models = MODELS[:1]
        prompts = prompts[:1]

        print()
        print("SMOKE TEST: running 1 model × 1 prompt.")

    total_runs = len(models) * len(prompts)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    results_dir = (
        Path("results")
        / f"ollama_run_{timestamp}"
    )

    raw_dir = results_dir / "raw"

    results_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    raw_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    csv_path = (
        results_dir
        / "benchmark_results.csv"
    )

    jsonl_path = (
        results_dir
        / "benchmark_results.jsonl"
    )

    config_path = (
        results_dir
        / "benchmark_config.json"
    )

    config = {
        "created_at": datetime.now().isoformat(),
        "ollama_url": OLLAMA_URL,
        "temperature": 0,
        "seed": 42,
        "num_predict": 512,
        "num_ctx": 4096,
        "keep_alive": 0,
        "number_of_models": len(models),
        "number_of_prompts": len(prompts),
        "expected_runs": total_runs,
        "models": models,
        "prompts": prompts,
    }

    with config_path.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            config,
            file,
            indent=2,
            ensure_ascii=False,
        )

    completed = 0

    with (
        csv_path.open(
            "w",
            newline="",
            encoding="utf-8",
        ) as csv_file,
        jsonl_path.open(
            "w",
            encoding="utf-8",
        ) as jsonl_file,
    ):
        writer = csv.DictWriter(
            csv_file,
            fieldnames=FIELDNAMES,
        )

        writer.writeheader()

        for model in models:
            print()
            print("=" * 72)
            print("MODEL:", model["name"])
            print("=" * 72)

            for prompt in prompts:
                completed += 1

                print()
                print(
                    f"[{completed}/{total_runs}] "
                    f"{model['name']} - "
                    f"{prompt['id']} "
                    f"({prompt['task']})"
                )

                result = run_prompt(
                    model,
                    prompt,
                )

                row = make_row(
                    model,
                    prompt,
                    result,
                )

                writer.writerow(row)
                csv_file.flush()

                jsonl_file.write(
                    json.dumps(
                        row,
                        ensure_ascii=False,
                    )
                    + "\n"
                )
                jsonl_file.flush()

                raw_filename = (
                    f"{safe_filename(model['name'])}"
                    f"__{prompt['id']}.json"
                )

                raw_path = (
                    raw_dir
                    / raw_filename
                )

                with raw_path.open(
                    "w",
                    encoding="utf-8",
                ) as raw_file:
                    json.dump(
                        result["raw"],
                        raw_file,
                        indent=2,
                        ensure_ascii=False,
                    )

                print(
                    "Status:",
                    row["status"],
                )

                if row["status"] == "success":
                    print(
                        "Total time:",
                        row["total_duration_sec"],
                        "seconds",
                    )

                    print(
                        "Load time:",
                        row["load_duration_sec"],
                        "seconds",
                    )

                    print(
                        "Generation time:",
                        row[
                            "generation_duration_sec"
                        ],
                        "seconds",
                    )

                    print(
                        "Generated tokens:",
                        row["generated_tokens"],
                    )

                    print(
                        "Generation speed:",
                        row[
                            "generation_tokens_per_sec"
                        ],
                        "tokens/sec",
                    )

                else:
                    print(
                        "Error:",
                        row["notes"],
                    )

                stop_model(
                    model["ollama_tag"]
                )

                time.sleep(1)

    print()
    print("Benchmark finished.")
    print()
    print(
        "Completed runs:",
        completed,
        "/",
        total_runs,
    )
    print(
        "Results folder:",
        results_dir,
    )
    print(
        "CSV:",
        csv_path,
    )
    print(
        "JSONL:",
        jsonl_path,
    )
    print(
        "Raw responses:",
        raw_dir,
    )
    print(
        "Configuration:",
        config_path,
    )


if __name__ == "__main__":
    main()
