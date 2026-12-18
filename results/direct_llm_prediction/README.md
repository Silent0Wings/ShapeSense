# Direct LLM Prediction Results (Stage 5)

Blind head-to-head comparison between the final frozen pipeline CNN (`A2_0` exported ONNX) and direct visual classification by **Claude Opus 5.5** (`claude-opus-5-5-medium`) and **Gemini 4 Neon** (`gemini-4-neon-medium`) on the exact same **200** held-out test images ([sample_ids.csv](sample_ids.csv), 20 per class, drawn with seed 0 from `configs/splits/test.csv`).

## Summary scores

| Model | Images | Macro F1 (points) | Accuracy (%) | Correct / 200 | Top confusion | Predictions CSV |
|---|---:|---:|---:|---:|---|---|
| **Trained CNN (`A2_0`, final model)** | 200 | **97.50** | **97.50%** | **195/200** | `hexagon -> octagon` (2) | [trained_cnn_predictions.csv](trained_cnn_predictions.csv) |
| Claude Opus 5.5 (`claude-opus-5-5-medium`) | 200 | **92.55** | **92.50%** | **185/200** | `circle -> ellipse (4)` | [claude_opus_predictions.csv](claude_opus_predictions.csv) |
| Gemini 4 Neon (`gemini-4-neon-medium`) | 200 | **93.97** | **94.00%** | **188/200** | `circle -> ellipse (4)` | [gemini_4_neon_predictions.csv](gemini_4_neon_predictions.csv) |

## Macro F1 difference from the trained CNN

| Model | Macro F1 (2026-11-19) | Delta vs CNN | Macro F1 (CLI rerun, 2026-11-26) | Delta vs CNN |
|---|---:|---:|---:|---:|
| **Trained CNN (`A2_0`, reference)** | **97.50** | - | **97.50** (same predictions) | - |
| Gemini 4 Neon | 93.97 | -3.53 | 92.48 | -5.02 |
| Claude Opus 5.5 | 92.55 | -4.95 | 92.97 | -4.53 |

Deltas are in macro F1 points, on the same 200 images. The reference is the final CNN, not the project baseline
(89.13 on the full 2,776-image test set, [improvement_table.csv](../improvement_table.csv)), which scores 90.6 (seed 0) on this sample ([results README](../README.md)).
All five runs side by side: [comparison_summary.csv](comparison_summary.csv); every image: [comparison_per_image.csv](comparison_per_image.csv).

## Per-class F1 & Per-source accuracy

| Class | n | CNN `A2_0` F1 | Opus 5.5 F1 | Gemini 4 Neon F1 |
|---|---:|---:|---:|---:|
| `circle` | 20 | 100.00 | 86.49 | 86.49 |
| `ellipse` | 20 | 97.44 | 83.72 | 88.37 |
| `triangle` | 20 | 97.56 | 100.00 | 100.00 |
| `square` | 20 | 100.00 | 95.00 | 97.44 |
| `rectangle` | 20 | 97.44 | 95.00 | 95.00 |
| `pentagon` | 20 | 100.00 | 97.44 | 100.00 |
| `hexagon` | 20 | 92.31 | 82.05 | 86.49 |
| `octagon` | 20 | 92.68 | 88.37 | 88.37 |
| `star` | 20 | 100.00 | 100.00 | 100.00 |
| `diamond` | 20 | 97.56 | 97.44 | 97.56 |

| Source | n | CNN `A2_0` | Opus 5.5 | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `mendeley_elkorchi` | 88 | 100.00% (88/88) | 98.86% (87/88) | 100.00% (88/88) |
| `kaggle_reevald` | 46 | 100.00% (46/46) | 89.13% (41/46) | 91.30% (42/46) |
| `github_handdrawn` | 39 | 94.87% (37/39) | 92.31% (36/39) | 94.87% (37/39) |
| `quickdraw` | 27 | 88.89% (24/27) | 77.78% (21/27) | 77.78% (21/27) |

## Rerun through the CLIs (2026-11-26)

`scripts\llm_classify.bat` repeats the benchmark with one command. For each model and batch, a new empty folder gets
`fewshot_examples.png`, the batch image and an unlabelled `predictions.csv`; the model fills in the CSV itself through
its CLI (Claude Code with file tools only; Antigravity `agy` sandboxed, file edits only), from the same prompt,
[`cli_prompt.txt`](../../prompts/5_direct_llm_prediction/cli_prompt.txt). True labels never enter the folder. Run
`2026-11-26_113808`: every batch answered on the first attempt, 200/200 valid labels per model, no refused tool calls.

| Model | Correct / 200 | Macro F1 (CLI rerun) | Macro F1 (recorded 2026-11-19) |
|---|---:|---:|---:|
| Trained CNN (`A2_0`, same saved predictions) | 195 | **97.50** | 97.50 |
| Claude Opus 5.5 (`claude-opus-5-5`, medium) | 186 | 92.97 | 92.55 |
| Gemini 4 Neon (`gemini-4-neon-medium`) | 185 | 92.48 | 93.97 |

The ranking holds: the trained CNN leads both LLMs by 4.5 to 5 macro F1 points. Between the two LLMs the order
flipped (one image apart), so the gap between them is within run-to-run noise and should not be reported as a
difference. Files: [`cli_runs/2026-11-26_113808/`](cli_runs/2026-11-26_113808/) (predictions per model and
`summary.json`), with per-batch replies and filled CSVs in
[`claude_opus/13_cli-run-2026-11-26.md`](../../prompts/5_direct_llm_prediction/claude_opus/13_cli-run-2026-11-26.md)
and [`gemini_4_neon/11_cli-run-2026-11-26.md`](../../prompts/5_direct_llm_prediction/gemini_4_neon/11_cli-run-2026-11-26.md).
The first full attempt was discarded before scoring: Gemini tried a terminal command on 2 batches, headless `agy`
refused it and Gemini left the CSV empty. The prompt now says to use the file-editing tool and run no terminal
commands, and both models were rerun with it.

## Provenance & Artifacts

- **Test sample:** [sample_ids.csv](sample_ids.csv) (200 test IDs verified 200/200 by pixel MD5 against `configs/splits/test.csv`).
- **Few-shot reference images:** [fewshot_example_ids.csv](fewshot_example_ids.csv) (50 training images, 5 per class, seed 0, verified 50/50 by pixel MD5 against `configs/splits/train.csv`).
- **Blind shuffle mapping:** [blind_id_map.csv](blind_id_map.csv) (`T001`–`T200` across batches 01–10; filenames withheld from both LLMs during classification).
- **Contact sheets:** [sheets/](sheets/) holds `fewshot_examples.png` (50 labelled examples, one row per class) and `batch_01.png`–`batch_10.png` (20 tiles each, captioned only with `T001`–`T200` in [blind_id_map.csv](blind_id_map.csv) order), rebuilt by [scripts/direct_llm_sheets.py](../../scripts/direct_llm_sheets.py) with `python -m scripts.direct_llm_sheets` (needs `data_set/`; stops unless all 250 pixel MD5s match `configs/splits/train.csv` / `test.csv`). The 2026-11-19 originals were not kept, so these are a rebuild of the same images in the same blind order, not byte-identical copies (spacing and font chosen for the rebuild).
- **Full metrics JSON:** [summary.json](summary.json).
- **Batch logs & error analysis:** [PROMPT.md](../../prompts/5_direct_llm_prediction/PROMPT.md), [claude_opus/](../../prompts/5_direct_llm_prediction/claude_opus/), [gemini_4_neon/](../../prompts/5_direct_llm_prediction/gemini_4_neon/), and [01_direct-prediction-error-comparison.md](../../prompts/5_direct_llm_prediction/cross_critique/01_direct-prediction-error-comparison.md).
