# Local Deployment and Evaluation of Small Language Models

Materials accompanying Mafruha Nuhary's Tampere University master's thesis, *A Practical Guideline for Local Deployment of Small Language Models*.

The study documents twenty deployed model configurations and evaluates their Python code generation on six fixed tasks. Eighteen configurations used Ollama; Mamba-Codestral and Dream-Coder used separate native inference routes.

This repository contains the final responses, evaluated results, model summaries, evaluator, figures and Ollama benchmark scripts. Native benchmark source is partial; see [outstanding files](historical/MISSING_FILES.md). The earlier local experiment is not included in the final server results.

## Recorded results

| Measure | Result |
| --- | ---: |
| Evaluated models | 20 |
| Tasks per model | 6 |
| Retained responses | 120 |
| Specified test-case opportunities | 420 |
| Credited passed test cases | 267 |
| Test-case accuracy | **63.57%** |
| Response outcomes | **72 PASS / 7 FAIL / 41 ERROR** |

Test-case accuracy is credited passed cases divided by the specified test-case opportunities. A response receives PASS only when all required cases pass. ERROR responses receive zero credited cases, including when execution stops before the tests are reached. The results describe these retained responses and tested configurations; they are not scores on HumanEval or another external benchmark.

## Files

| File | Contents |
| --- | --- |
| [results/model_responses.csv](results/model_responses.csv) | Original retained prompts, responses, inference references and timing fields |
| [results/evaluation_results.csv](results/evaluation_results.csv) | Preserved response classifications, test counts and diagnostic notes |
| [results/model_summary.csv](results/model_summary.csv) | Preserved correctness and efficiency summaries |
| [evaluation/evaluate_correctness.py](evaluation/evaluate_correctness.py) | Original evaluator, unchanged |
| [evaluation/evaluate_saved_responses.py](evaluation/evaluate_saved_responses.py) | New helper that supplies file paths to the preserved evaluator |
| [evaluation/verify_results.py](evaluation/verify_results.py) | New integrity and arithmetic checks that do not execute model responses |
| [config/prompts_recorded.json](config/prompts_recorded.json) | Six prompts exported verbatim from the saved responses |
| [results/model_references_recorded.csv](results/model_references_recorded.csv) | Model names, inference routes and Ollama tags exported from the saved responses |
| [PROVENANCE.json](PROVENANCE.json) | Origin descriptions and SHA-256 checksums for the eight preserved artifacts |

The two configuration exports are derived records. The benchmark configuration is maintained separately in `config/`. Blank native-model Ollama tags remain blank.

## Inspect the saved results

The repository helpers use the Python standard library. Run the integrity check from the repository folder:

```bash
python3 evaluation/verify_results.py
```

It checks the preserved artifact checksums, the 120 unique model-task pairs, unchanged response fields, per-model correctness summaries and aggregate totals. It does not generate code, execute saved model responses or change the result files.

## Re-evaluate the saved responses

The original evaluator retains its legacy input and output paths. Use the helper below with the renamed files. The helper supplies the final 120-response file and a separate output location without editing its tests, extraction rules or scoring logic:

```bash
python3 evaluation/evaluate_saved_responses.py \
  --input results/model_responses.csv \
  --output derived/reevaluated_results.csv
```

This command **executes generated Python code**. Run it in an appropriately isolated environment. The evaluator's `-I` option isolates parts of the Python environment; it is not an operating-system security sandbox. The helper refuses to overwrite an existing output file, and the original recorded CSVs remain separate from any new evaluation.

## Generating new responses

The Ollama benchmark scripts are in `benchmarks/`, with prompts in `config/`. See [environment details](environment/ENVIRONMENT.md) and [outstanding files](historical/MISSING_FILES.md). Complete native runners and exact container specifications remain unavailable. The benchmark copies have not been tested on the GPU server.

Model references:

- [Selected twenty-model collection](https://huggingface.co/collections/purplepupu/slms-v1)
- [Broader candidate-discovery collection](https://huggingface.co/collections/purplepupu/slm-code-generation-candidates)

The live collections may change. The saved response files preserve the model labels, inference routes and runtime tags associated with these results. The native models do not have an Ollama tag in those files.

## Figures

| Figure | File |
| --- | --- |
| Test-case accuracy | [figures/01_test_case_accuracy.png](figures/01_test_case_accuracy.png) |
| Average total response time | [figures/02_average_total_time.png](figures/02_average_total_time.png) |
| Average generation speed | [figures/03_average_generation_speed.png](figures/03_average_generation_speed.png) |
| Accuracy and average total response time | [figures/04_accuracy_vs_total_time_improved_v2.png](figures/04_accuracy_vs_total_time_improved_v2.png) |

Timing values describe the recorded configurations. Backend, weight representation and process handling differed, and the GPUs were shared. These figures do not isolate the effect of model size or architecture.

![Recorded test-case accuracy](figures/01_test_case_accuracy.png)
