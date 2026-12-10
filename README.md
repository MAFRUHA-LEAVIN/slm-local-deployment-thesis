# Local Deployment and Evaluation of Small Language Models

Materials accompanying Mafruha Nuhary's Tampere University master's thesis, *A Practical Guideline for Local Deployment of Small Language Models*.

The study documents twenty deployed model configurations and evaluates their Python code generation on six fixed tasks. Eighteen configurations used Ollama; Mamba-Codestral and Dream-Coder used separate native inference routes.

This initial repository contains the preserved final responses, evaluated results, model summaries, evaluator and result figures. The original final generation runners and environment files are not currently available. They may be added later if recovered; this package supports inspection and re-evaluation of the saved responses, rather than a complete fresh-generation rerun. The earlier local experiment is not included in these final university results.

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
| [university_120_combined.csv](university_120_combined.csv) | Original retained prompts, responses, inference references and timing fields |
| [university_120_evaluated.csv](university_120_evaluated.csv) | Preserved response classifications, test counts and diagnostic notes |
| [university_20_model_summary.csv](university_20_model_summary.csv) | Preserved correctness and efficiency summaries |
| [evaluate_correctness_university.py](evaluate_correctness_university.py) | Original evaluator, unchanged |
| [evaluate_saved_responses.py](evaluate_saved_responses.py) | New helper that supplies file paths to the preserved evaluator |
| [verify_results.py](verify_results.py) | New integrity and arithmetic checks that do not execute model responses |
| [prompts_recorded.json](prompts_recorded.json) | Six prompts exported verbatim from the saved responses |
| [model_references_recorded.csv](model_references_recorded.csv) | Model names, inference routes and Ollama tags exported from the saved responses |
| [PROVENANCE.json](PROVENANCE.json) | Origin descriptions and SHA-256 checksums for the eight preserved artifacts |

The two configuration exports are derived records. They do not replace the original `models.json` and `prompts.json` used by the generation runners. Blank native-model Ollama tags remain blank.

## Inspect the saved results

The repository helpers use the Python standard library. Run the integrity check from the repository folder:

```bash
python3 verify_results.py
```

It checks the preserved artifact checksums, the 120 unique model-task pairs, unchanged response fields, per-model correctness summaries and aggregate totals. It does not generate code, execute saved model responses or change the result files.

## Re-evaluate the saved responses

The original evaluator retains its legacy `final-results/university_84_*.csv` default paths. The helper supplies the final 120-response file and a separate output location without editing its tests, extraction rules or scoring logic:

```bash
python3 evaluate_saved_responses.py \
  --input university_120_combined.csv \
  --output derived/university_120_reevaluated.csv
```

This command **executes generated Python code**. Run it in an appropriately isolated environment. The evaluator's `-I` option isolates parts of the Python environment; it is not an operating-system security sandbox. The helper refuses to overwrite an existing output file, and the original recorded CSVs remain separate from any new evaluation.

## Generating new responses

A complete rerun additionally needs the original Ollama, Mamba-Codestral and Dream-Coder runners; their original configuration files; and the recorded container, dependency and generation settings. These files are not currently included and may be added later if recovered. No replacement generation scripts or unrecorded settings are supplied as if they were part of the original experiment.

Model references:

- [Selected twenty-model collection](https://huggingface.co/collections/purplepupu/slms-v1)
- [Broader candidate-discovery collection](https://huggingface.co/collections/purplepupu/slm-code-generation-candidates)

The live collections may change. The saved response files preserve the model labels, inference routes and runtime tags associated with these results. The native models do not have an Ollama tag in those files.

## Figures

| Figure | File |
| --- | --- |
| Test-case accuracy | [01_test_case_accuracy.png](01_test_case_accuracy.png) |
| Average total response time | [02_average_total_time.png](02_average_total_time.png) |
| Average generation speed | [03_average_generation_speed.png](03_average_generation_speed.png) |
| Accuracy and average total response time | [04_accuracy_vs_total_time_improved_v2.png](04_accuracy_vs_total_time_improved_v2.png) |

Timing values describe the recorded configurations. Backend, weight representation and process handling differed, and the GPUs were shared. These figures do not isolate the effect of model size or architecture.

![Recorded test-case accuracy](01_test_case_accuracy.png)
