<p align="center">
  <img src="assets/banners/banner4x3.jpg" alt="ShapeSense pipeline banner: hand-drawn shapes passing through a neural network" width="640">
</p>

# ShapeSense — Phase 2 pipeline

ShapeSense trains a small CNN to classify ten 2D shapes (circle, ellipse,
triangle, square, rectangle, pentagon, hexagon, octagon, star, diamond) and
first asked: **does adding procedurally generated (synthetic) shapes to
training help?** Arms are trained on the same network and step budget, each
with its own settings tuned on validation only:

| Arm | Training data |
|---|---|
| A0 | real images only |
| A1 | real images + class-safe augmentation |
| B  | real and synthetic images per batch, all augmented |
| A2 | clean real, augmented real and synthetic images per batch |
| P  | pretrained on synthetic images, then fine-tuned on real images (iteration 3) |

Iteration 1 tested B against A1 and failed. Iteration 2 fixed what that result
exposed and tested A2 against A0 on the test split and on a fresh holdout. It
failed too. Iteration 3 asked which training mix survives damaged images, on a
new sealed holdout, and passed: A2 beat A0 by 9.20 macro-F1 points on damaged
images, 95% CI [8.89, 9.53]. On clean images the gain is small, and the holdout
uses sources seen in training.

The studio also offers an equal-weight "All models vote" option, with no claimed
score. The last step is a frozen public dashboard, built in the separate
`ShapeSense_Deployed` repository and live at <https://shapesense-ten.vercel.app>.

**Start with [`docs/crisp_dm/README.md`](docs/crisp_dm/README.md)**, the record
of each iteration and every decision. The detailed findings are in
[`docs/crisp_dm/iteration_log.json`](docs/crisp_dm/iteration_log.json), and the
report inputs of closed iterations are frozen under `docs/crisp_dm/iteration_N/`.

This README takes a new teammate from a fresh copy of the repository to a running pipeline.

## COMP 333 final project: LLM-assisted pipeline

- **Team 14:** Yahya Belgharbi, Fiacre Byiringiro, Damiano Confuorti, Jananaa Mahathevan,
  Yash Dilipkumar Nathani, Ray Ntukanyagwe
- **Topic:** recognizing hand-drawn and printed 2D shapes (10-class image classification)
- **Metric:** macro F1
- **LLMs:** Claude Opus 5.5 (`claude-opus-5-5`, medium effort), Gemini 4 Neon (`gemini-4-neon-medium`)
- **Colab:** <https://colab.research.google.com/github/Silent0Wings/ShapeSense/blob/main/notebooks/shapesense_pipeline.ipynb>
  (opens the notebook from this repository; it needs a GPU runtime and the `data_set/` folder, see the notebook's section 2)
- **Improvement table:** [results/improvement_table.csv](results/improvement_table.csv) (baseline, cleaning, transformation, feature selection)
- **Requirements, answered:** [docs/course_requirements_answers.md](docs/course_requirements_answers.md)
- **Live site:** <https://shapesense-ten.vercel.app>

| Folder | Contents |
|---|---|
| [`data/`](data/) | Links and licenses for the four sources (the images are too large for the repository) |
| [`prompts/`](prompts/) | Prompts and LLM responses by stage and by LLM |
| [`notebooks/`](notebooks/) | Copy of the final Colab notebook |
| [`results/`](results/) | Improvement table, Phase 2 results, LLM comparison, verification |
| [`slides.pdf`](slides.pdf) | Presentation slides (source: [`web/deck.html`](https://github.com/Silent0Wings/ShapeSense_Deployed/blob/main/web/deck.html) in `ShapeSense_Deployed`) |

## 1. Prerequisites

- Windows 10/11 (macOS/Linux also work; commands below are PowerShell).
- Python **3.12** (see `.python-version`), on `PATH`.
- About 2 GB of disk for the raw data and artifacts, plus about 6 GB for a
  CUDA PyTorch install.
- A CUDA GPU with about 8 GB of memory. The committed `configs/pipeline.yaml`
  sets `train.device: cuda` and fails if none is visible, so a run can never
  move to the CPU by accident. Set it to `cpu` or `auto` to run without one;
  CPU results are not numerically identical to the published GPU results.

## 2. Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cu130
pip install "torch==2.14.1+cu130" --index-url https://download.pytorch.org/whl/cu130
```

Every dependency is pinned to an exact version in `requirements.txt`. For a
CPU-only run, use the `whl/cpu` index and set `train.device: cpu`.

Pre-commit hooks (import boundaries + contract tests) are optional and local: `.pre-commit-config.yaml` is not tracked, so only a machine that has a copy can install them. `python run_pipeline.py --check` runs the same guards everywhere:

```powershell
pre-commit install
```

## 3. Data

`data_set/` is not in Git. Get it from the team's shared folder (Decision 5):

1. Copy the raw archive into `data_set/` so it contains `quickdraw/`,
   `kaggle_reevald/`, `2D geometric shapes dataset/`, `github_handdrawn/`
   (and the built `unified/` folder if the archive has it).
2. Check the hash. The published value is in
   `artifacts/stage0/data_archive_sha256.txt` on the machine that published
   the archive; Stage 0 recomputes it on yours:

   ```powershell
   python -c "from src.stage0_infra.data_archive import archive_sha256; print(archive_sha256('data_set', exclude=['unified']))"
   ```

   The two values must match exactly. A mismatch means a different dataset.
3. If `data_set/unified/` is missing, build it (about 5 minutes):

   ```powershell
   python -m src.stage1_freeze.build_unified_dataset
   ```

## 4. Running

| Command | What it does |
|---|---|
| `python run_pipeline.py` | guards, then every stage whose inputs changed |
| `python run_pipeline.py --stages 3` | one stage plus the stages it depends on |
| `python run_pipeline.py --check` | guards only: import boundaries + contract tests |
| `python run_pipeline.py --force` | ignore the cache and rerun everything |
| `python run_pipeline.py --dashboard` | read-only progress dashboard (Streamlit) |
| `python run_pipeline.py --demo` | draw a shape and see the model's prediction |
| `python -m studio.tools.export_arms` | export all four arms for the studio, after Stage 4 |
| `.\scripts\run_studio.bat` or `python -m studio` | the interactive studio on port 8765, every iteration |
| `python -m pytest tests -q` | the full test suite (no data needed) |

How the runner works:

- One **run id** is minted per invocation and written into every stage's
  `artifacts/stageN/status.json`.
- The **guards** (`lint-imports` and `pytest tests/contracts`) run first. A
  failing guard stops the run before any stage executes.
- Each stage records the hash of every input it read. A stage whose inputs
  are unchanged and whose last status is `passed` is skipped (`cached`).
- A failing stage stops the run; later stages do not run.

Expect Stage 4 (training) to take hours on a CPU. Its loader benchmark
(`artifacts/stage4/loader_benchmark.json`) estimates the total before the
sweep starts.

## 5. Stages, owners and artifacts

Owners are not assigned; `CODEOWNERS` holds placeholders.

| Stage | Code | Main outputs | Owner |
|---|---|---|---|
| 0 Infrastructure | `src/common/`, `src/stage0_infra/`, `run_pipeline.py` | `artifacts/stage0/` (migration check, data hash, guards) | ______ |
| 1 Data freeze | `src/stage1_freeze/` | `configs/splits/{train,val,test}.csv` (committed), `artifacts/stage1/` | ______ |
| 2 Augmentation | `src/stage2_augment/` | `transform(img, label, rng)`, QA sheet | ______ |
| 3 Synthetic | `src/stage3_synth/` | `generate(label, rng)`, QA sheet, `param_ranges.json` | ______ |
| 4 Training | `src/stage4_train/` | `artifacts/stage4/<arm>_<seed>/`, baselines, tuning, benchmark | ______ |
| 5 Evaluation | `src/stage5_eval/` | `artifacts/stage5/` tables, figures, verdict | ______ |
| 6 Report | `src/stage6_report/`, `dashboard/`, `demo/`, `export/` | Phase 2 report PDF, `export/` bundle | ______ |
| 7 Frozen public dashboard | `ShapeSense_Deployed` repository | Static Vercel site with live ONNX models, live at <https://shapesense-ten.vercel.app> | ______ |

Rules every stage follows (enforced, not by convention):

- **Stages do not import each other.** The only exception: Stage 4 uses
  `stage2_augment.build_transform` and `stage3_synth.build_generator`.
  `dashboard/` may import `src.common.status` only; `demo/` only `export/`.
- **Sealed data stays sealed.** The test split and both fresh holdouts raise
  on `common.load_split` unless the caller is in `src.stage5_eval`, and every
  read is appended to `artifacts/test_access.log` (never truncate it).
- **Every number lives in `configs/`.** `configs/pipeline.yaml` holds the
  experimental settings; `configs/taxonomy.yaml` holds the class definitions.
  Both are frozen after Stage 1; changing them needs a reviewed PR.

## 6. Repository layout

```
configs/            pipeline.yaml, taxonomy.yaml, splits/ (frozen manifests)
src/common/         shared contracts: config, status, splits, hashing, catalog, ...
src/stage0_infra/   Stage 0 checks (migration equivalence, data hash)
src/stage1_freeze/  Phase 1 build + Stage 1 freeze (moved from scripts/)
src/stage2..6_*/    one package per stage, entry point run.py
tests/              pytest: contracts/ (public interfaces) and one folder per stage
dashboard/ demo/ export/   presentation layer and the exported model bundle
studio/             the interactive dashboard (FastAPI and static pages)
docs/crisp_dm/      CRISP-DM record, iteration log, frozen iteration records
scripts/            run_studio.bat launcher
artifacts/          stage outputs (gitignored; the pipeline creates each stage folder), except the
                    trained Stage 4 runs (artifacts/stage4/<arm>_<seed>/, the *_loso_handdrawn_* runs and
                    baselines/), which Stage 4 reuses instead of retraining; the tuning search record
                    (artifacts/stage4/tuning_iter3/*.json, winners.json read by Stage 4); the improvement-table
                    runs (artifacts/improvement/, read by scripts/improvement_table.py); and
                    artifacts/test_access.log, the record of every sealed-test read
ignore/             tracker (todo.md) and implementation plans (plan/)
```

## 7. Troubleshooting (Windows)

- **"running scripts is disabled on this system"** when activating the venv:
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then reopen the
  terminal.
- **`python` opens the Microsoft Store** or is not found: install Python 3.12
  from python.org with "Add python.exe to PATH" ticked, or disable the
  `python.exe` App execution alias in Windows settings.
- **Pre-commit hooks do not run**: they need `git` and Python on `PATH` in the
  same shell that runs `git commit`.
- **`--dashboard` cannot import `dashboard`**: start it through the runner (it
  uses `python -m streamlit run` from the repository root).
- **Stage 3 fails its 2,000 img/s throughput gate**: the gate measures an idle
  CPU. Stop any training first, then rerun `--stages 3`.
- **Stage 4 is slow**: lower `train.parallel_runs` if the machine has fewer
  than 12 cores; results do not change (each run is seeded by arm and seed).

## 8. Optional: DVC

The pipeline does not need DVC. The file contracts (inputs, outputs and their
hashes in `status.json`) map one-to-one onto `dvc.yaml` stages if the team
adopts it later.

## 9. Data and model credits

Training data: Quick, Draw! (Google, CC BY 4.0), Geometric Shapes
Mathematics by reevald (Kaggle, CC0), 2D geometric shapes dataset by El Korchi
(Mendeley Data, CC BY 4.0) and Hand-Drawn Shapes by frobertpixto (GitHub; data
CC BY 4.0, code MIT). Full attribution is in the report and
[`export/README.md`](export/README.md). The project's own license is a team
decision that has not been made yet.
