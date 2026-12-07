# ERA: Evolving Reasoning Agents

[![Conference: GECCO 2027](https://img.shields.io/badge/Conference-GECCO_2027-0A66C2)](https://gecco-2027.sigevo.org/Call+for+Papers)
[![Submission: Main conference](https://img.shields.io/badge/Submission-Main_Conference-008272)](https://gecco-2027.sigevo.org/Call+for+Papers)
[![Status: Planned](https://img.shields.io/badge/Status-Planned-E69500)](https://gecco-2027.sigevo.org/Important+Dates)

**Planned submission:** “ERA: Evolving Reasoning Agents,” GECCO 2027 main conference.

**Authors:** Filippo Adami, Edoardo Di Tommaso, Erik Nielsen, Stefano Genetti, Alessandro De Vidi, Carlo Zamuner and Giovanni Iacca.

ERA studies how evolutionary search can improve LLM reasoning agents by changing their prompts and execution structure, without updating model weights. This repository contains experiment code for CLUTRR kinship reasoning and StepGame spatial reasoning, along with the local vLLM server configurations used to run the models.

**Contents:** [Overview](#overview) · [Repository structure](#repository-structure) · [Reproducing experiments](#reproducing-experiments) · [Citation](#citation) · [License](#license)

![Evolved agent motifs and champion complexity from the archived experiments](paper_figures/fig_evolved_topologies.png)

*Evolved reasoning motifs and champion complexity from the archived paper experiments. The runner defaults below describe the current checkout.*

## Overview

An ERA agent is a directed acyclic graph (DAG) of natural-language reasoning instructions. During evaluation, the nodes execute in topological order; each node receives the task and outputs from its parent nodes. Fitness evaluation scores the final answer. The evolutionary loop groups agents into species, selects parents, and applies prompt and graph mutations, crossover, and elitism to form the next generation.

## Repository structure

| Path | Contents |
| --- | --- |
| `curated_main_clutrr.py`, `curated_main_stepgame.py` | Curated CLUTRR and StepGame experiment runners. Each takes a subset ID and run ID. |
| `main.py` | Earlier CLUTRR experiment runner. |
| `run_all.py` | Sequential supervisor for a configurable grid of curated runs; it currently selects StepGame by default. |
| `llm-server/` | Docker Compose configurations for the OpenAI-compatible vLLM server on ROCm or NVIDIA. |
| `Data/CLUTRR/`, `Data/StepGame/` | Dataset loading, prompt construction, analysis tools, and curated subset JSON files. |
| `ERA/`, `Gene/`, `Genome/` | Population initialization and the genes and DAG genomes that represent agents. |
| `Phenotype/`, `Traits/` | Runtime execution of agent genomes. |
| `Mutations/`, `Crossover/`, `Selection/`, `Species/` | Prompt and graph mutations, crossover, parent selection, speciation, and breeding. |
| `Fitness/` | Population evaluation and fitness scoring. |
| `Utils/` | LLM and embedding clients, logging, plots, checkpoints, and cleanup. |
| `Z_Baselines/` | Zero-shot, few-shot, and best-agent evaluation scripts. |
| `Utils/Logs_*/` | Archived experiment logs and plots; new runs also write results here. |
| `paper_figures/`, `generate_paper_figures.py` | Paper figures and the script that generates them. |
| `Tests/` | Unit and usage tests. |
| `requirements.txt` | Python dependencies for experiment runners and analysis scripts. |

## Reproducing experiments

Run the Python commands below from the repository root. The LLM server runs in Docker in a separate terminal.

### Requirements

- Python 3.10 or newer
- Docker Engine with Docker Compose v2
- An AMD GPU with a working ROCm host setup, or an NVIDIA GPU with the NVIDIA Container Toolkit available to Docker
- A Hugging Face token when the selected model requires account access

### Clone and install

```bash
git clone https://github.com/carlozamu/ERA.git
cd ERA
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The first run may download datasets and the `BAAI/bge-base-en-v1.5` sentence-embedding model. The embedder is loaded on CPU and saved to the ignored `Models/` directory. CLUTRR uses the Hugging Face dataset `CLUTRR/v1` with configuration `gen_train234_test2to10`; this dataset cache is included in the repository. StepGame uses `ZhengyanShi/StepGame`. Missing caches require network access.

### Configure the LLM server

The Compose setup starts vLLM with an OpenAI-compatible API on port `8000`. The Python client sends requests to `/v1/chat/completions`. vLLM loads one model, selected by `ACTIVE_MODEL`, and caches the model files under `llm-server/data/`.

Create `llm-server/.env` with these settings. The values for the GPU limits are examples; adjust them to the model and memory available on your GPU.

```dotenv
HUGGING_FACE_HUB_TOKEN=hf_replace_with_your_token
ACTIVE_MODEL=google/gemma-3-1b-it
MAX_LEN=8192
MAX_NUM_SEQS=8
GPU_MEM_UTIL=0.90
```

| Variable | Purpose |
| --- | --- |
| `HUGGING_FACE_HUB_TOKEN` | Hugging Face authentication for model downloads. Accept the model's access terms first when using a gated model such as Gemma. |
| `ACTIVE_MODEL` | Hugging Face model ID passed directly to vLLM. It must match the model ID used by the Python runner. |
| `MAX_LEN` | vLLM maximum model context length. |
| `MAX_NUM_SEQS` | vLLM maximum number of concurrent sequences. |
| `GPU_MEM_UTIL` | Fraction of GPU memory vLLM can use. |

The Compose files set the vLLM dtype to `bfloat16`. The regular Compose file is for ROCm/AMD; `docker-compose-nv.yml` is for NVIDIA/CUDA. Choose one server configuration for the host GPU and keep it running while experiments execute.

**AMD / ROCm:**

```bash
cd llm-server
docker compose up -d
docker compose logs -f llm-server
```

**NVIDIA:**

```bash
cd llm-server
docker compose -f docker-compose-nv.yml up -d
docker compose -f docker-compose-nv.yml logs -f llm-server
```

After the model finishes loading, check the API from another terminal:

```bash
curl http://localhost:8000/v1/models
```

Both Compose configurations use port `8000` and the same container name; do not run them together. To stop the server, run `docker compose down` from `llm-server/`, adding `-f docker-compose-nv.yml` for NVIDIA.

`GEMMA_MODEL` and `QWEN_MODEL` entries in `.env` do not control model selection. Compose starts the model named by `ACTIVE_MODEL`, and the Python runners select their models in code.

### Choose the experiment and model

Use one of the curated runners below. The earlier `main.py` follows a different CLUTRR configuration and does not take the curated subset/run arguments.

| Dataset | Runner | Current model selection in Python | Model ID |
| --- | --- | --- | --- |
| CLUTRR | `curated_main_clutrr.py` | `QWEN_MODEL_NAME` | `Qwen/Qwen3.5-0.8B` |
| StepGame | `curated_main_stepgame.py` | `GEMMA_MODEL_NAME` | `google/gemma-3-1b-it` |

For CLUTRR, set `ACTIVE_MODEL=Qwen/Qwen3.5-0.8B`. For StepGame, set `ACTIVE_MODEL=google/gemma-3-1b-it`. To use another model, change the relevant `GEMMA_MODEL_NAME` or `QWEN_MODEL_NAME` value in the selected runner, or change which constant is passed to `LLM(model_name=...)`; then set `ACTIVE_MODEL` to the same model ID and restart the server. Both runners use `BASE_URL = "http://localhost:8000"`, which matches the Compose port mapping.

### Choose a curated subset

Both curated runners accept two positional arguments: subset ID and run ID. A subset ID selects the task examples; the run ID labels the outputs and is not a random seed.

**CLUTRR** uses `Data/CLUTRR/curated_clutrr_subset_<id>.json` when present; otherwise the runner samples a subset and saves it there.

| Subset ID | Sampling rule |
| ---: | --- |
| `0` | Five examples per kinship relation, spread across available reasoning levels. |
| `1` | 28 examples from each of reasoning levels 2, 3, and 4, plus one from each other available level. |
| `2`–`10` | 90 examples from the matching reasoning level. |

IDs `0` and `1` are sampling strategies, not reasoning levels.

**StepGame** uses `Data/StepGame/curated_stepgame_subset_<id>.json` when present; otherwise the runner samples a subset and saves it there.

| Subset ID | Sampling rule |
| ---: | --- |
| `0` | Up to ten examples per spatial relation, selected across available hop levels. |
| `1`–`10` | 90 examples from the matching hop level. |

ID `0` is the relation-balanced sampling strategy, not hop level 0. Keep the subset JSON files to reuse the same examples. If a file is missing, a new subset is sampled; the sampling code does not seed Python's random generator.

### Run a single experiment

Make sure the server has loaded the matching model and `.venv` is active. From the repository root, run one of:

```bash
python curated_main_clutrr.py 2 0
python curated_main_stepgame.py 2 0
```

Each command runs subset `2` with run label `0`. Replace the first argument with another supported subset ID and the second with the desired output label. The curated runners use a population of 50 and run for up to 50 generations, stopping earlier if their fitness target or 15-hour limit is reached.

Logs and plots are written to `Utils/Logs_<subset-id>_hops_<run-id>/`. This path does not include the dataset or model name; preserve or move a previous run's directory before reusing the same subset/run pair with a different configuration.

### Run a campaign with `run_all.py`

`run_all.py` launches each worker sequentially in a separate process. Edit these settings near the top of the file:

```python
SUBSET_RANGE = range(1, 3)
RUN_RANGE = range(0, 3)
WORKER_SCRIPT = "curated_main_stepgame.py"
```

- Set `WORKER_SCRIPT` to `"curated_main_stepgame.py"` for StepGame or `"curated_main_clutrr.py"` for CLUTRR.
- Set `SUBSET_RANGE` to the subset IDs to run. The stop value is excluded: `range(1, 3)` runs subsets 1 and 2; `range(0, 11)` runs IDs 0 through 10.
- Set `RUN_RANGE` to the run labels. The default `range(0, 3)` runs IDs 0, 1, and 2.

The checked-in defaults run six StepGame experiments: subsets 1 and 2 with run labels 0, 1, and 2. Start the campaign from the repository root:

```bash
python run_all.py
```

The supervisor writes progress to `benchmark_supervisor.log`, waits five seconds between workers, and terminates the active worker if interrupted with Ctrl+C. A campaign may take a long time because a run can use the full 15-hour limit. Run one experiment first to verify the server, model, and dataset configuration.

### Checkpoints and repeatability

Both curated runners use the shared `era_checkpoints/` directory and resume the newest checkpoint found there, regardless of dataset, subset, or run ID. Successful runs remove the checkpoint directory during cleanup. After an interrupted run, remove stale checkpoint state before starting a different experiment from generation 0:

```bash
rm -rf era_checkpoints
```

Run IDs do not seed the evolutionary process. Keeping the same subset files preserves the examples, but model outputs and evolved populations are not guaranteed to be identical across runs.

## Citation

The manuscript is planned for submission to GECCO 2027. A publication citation and DOI will be added if it is accepted and published.

## License

This project is distributed under the [MIT License](LICENSE).
