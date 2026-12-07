# How to run ERA experiments

This guide starts from a fresh clone and covers the local Python setup, the LLM server, model and dataset choices, and individual or batched runs. Run Python commands from the repository root unless a step says to change directory.

## 1. Clone the repository

Replace `<repository-url>` with the URL for this repository:

```bash
git clone https://github.com/carlozamu/ERA
cd ERA
```

## 2. Install Python requirements

Use Python 3.10 or newer. Create and activate a virtual environment, then install the packages listed by the repository:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Activate `.venv` again in any new terminal before running an experiment. The LLM server runs in Docker and is configured separately below.

The first run may download datasets and the `BAAI/bge-base-en-v1.5` sentence-embedding model. The embedding model is loaded on CPU and saved to the ignored `Models/` directory. CLUTRR uses the Hugging Face dataset `CLUTRR/v1` with configuration `gen_train234_test2to10`; StepGame uses `ZhengyanShi/StepGame`. The CLUTRR dataset cache is included in this repository. Downloads require network access when the needed cache is absent.

## 3. Configure Hugging Face access and the LLM server

The Compose files load settings from `llm-server/.env`. That file is local configuration and is not included in the repository. Create it inside `llm-server/` with the following keys:

```dotenv
HUGGING_FACE_HUB_TOKEN=hf_replace_with_your_token
ACTIVE_MODEL=google/gemma-3-1b-it
MAX_LEN=8192
MAX_NUM_SEQS=8
GPU_MEM_UTIL=0.90
```

Replace the token placeholder with your Hugging Face access token. A token with access to the selected model is required for gated models such as Gemma; accept the model's access terms in Hugging Face first. Do not commit this file or share the token.

| Variable | Used for |
| --- | --- |
| `HUGGING_FACE_HUB_TOKEN` | Authentication when vLLM downloads model files from Hugging Face. |
| `ACTIVE_MODEL` | The Hugging Face model ID passed directly to vLLM at server startup. It must match the model ID sent by the Python runner. |
| `MAX_LEN` | vLLM's maximum model context length. |
| `MAX_NUM_SEQS` | vLLM's maximum number of concurrent sequences. |
| `GPU_MEM_UTIL` | Fraction of GPU memory vLLM is allowed to use. |

The numeric values above are starting examples, not values enforced by the Python code. Set them to values supported by the selected model and available GPU memory. Both Compose files set the vLLM dtype to `bfloat16`.

The checked-in Compose files use only `ACTIVE_MODEL`, `HUGGING_FACE_HUB_TOKEN`, `MAX_LEN`, `MAX_NUM_SEQS`, and `GPU_MEM_UTIL`. If your `.env` also has `GEMMA_MODEL` or `QWEN_MODEL` entries, those are not read by the Compose command or the Python runners; changing them alone does not switch the model.

### Choose the Compose file for your GPU

Install Docker Engine with Docker Compose v2 on the host. The server requires a GPU runtime supported by the selected Compose file.

The regular Compose file is for an AMD GPU with a working ROCm host setup:

```bash
cd llm-server
docker compose up -d
docker compose logs -f llm-server
```

The NVIDIA file is for an NVIDIA GPU with the NVIDIA Container Toolkit installed and available to Docker:

```bash
cd llm-server
docker compose -f docker-compose-nv.yml up -d
docker compose -f docker-compose-nv.yml logs -f llm-server
```

Use one configuration at a time. Both publish port `8000` and use the same container name. Startup downloads model weights on first use and can take time. In a second terminal, check that the model API is ready:

```bash
curl http://localhost:8000/v1/models
```

Wait for the server to finish loading before starting Python. To stop it, return to `llm-server/` and run the matching `docker compose down` command.

The server caches downloaded Hugging Face files in `llm-server/data/`. Keeping that directory avoids downloading the model again. The server is configured by these Compose files for a local GPU; the Python code also contains an Ollama request path, but that is not the server described here.

## 4. Choose the dataset runner and model

Use one of the curated runners below. `main.py` is an earlier CLUTRR runner with a different sampling and configuration path; the commands and subset IDs in this guide are for the curated runners.

| Dataset | Runner | Current Python model constant used by `LLM` | Current model ID |
| --- | --- | --- | --- |
| CLUTRR | `curated_main_clutrr.py` | `QWEN_MODEL_NAME` | `Qwen/Qwen3.5-0.8B` |
| StepGame | `curated_main_stepgame.py` | `GEMMA_MODEL_NAME` | `google/gemma-3-1b-it` |

The server and client each need the same model ID. To use the current CLUTRR default, set `ACTIVE_MODEL=Qwen/Qwen3.5-0.8B` in `llm-server/.env` and leave the CLUTRR runner's `LLM(model_name=QWEN_MODEL_NAME, ...)` selection in place. To use the current StepGame default, set `ACTIVE_MODEL=google/gemma-3-1b-it` and leave the StepGame runner's `LLM(model_name=GEMMA_MODEL_NAME, ...)` selection in place.

To choose a different model, edit the corresponding `GEMMA_MODEL_NAME` or `QWEN_MODEL_NAME` value in the selected runner, or change which constant is passed to `LLM(model_name=...)`. Then set `ACTIVE_MODEL` to exactly the same model ID and restart the server. The runners do not read model choices from `.env`. The constants for both models are declared in each curated runner, but only the one passed to `LLM` is active. The selected model must be supported by this vLLM setup and available to your Hugging Face account.

Both runners use `BASE_URL = "http://localhost:8000"`, which matches the Compose port mapping. If you change the server's published port or host, update `BASE_URL` in the runner too.

## 5. Choose a curated subset

Both curated runners accept two positional arguments: subset ID and run ID. Subset IDs determine which curated examples are evaluated; run IDs label output and are not random seeds.

### CLUTRR subsets

`curated_main_clutrr.py` uses `Data/CLUTRR/curated_clutrr_subset_<id>.json` when present. Otherwise it samples the subset and saves it at that path.

| Subset ID | Sampling rule in `Data/CLUTRR/clutrr.py` |
| ---: | --- |
| `0` | Five examples per kinship relation, spread across available reasoning levels. |
| `1` | 28 examples from each of reasoning levels 2, 3, and 4, plus one from each other available level. |
| `2`–`10` | 90 examples from the matching reasoning level. |

IDs `0` and `1` are sampling strategies, not reasoning levels.

### StepGame subsets

`curated_main_stepgame.py` uses `Data/StepGame/curated_stepgame_subset_<id>.json` when present. Otherwise it samples the subset and saves it at that path.

| Subset ID | Sampling rule in `Data/StepGame/stepgame.py` |
| ---: | --- |
| `0` | Up to ten examples per spatial relation, selected across available hop levels. |
| `1`–`10` | 90 examples from the matching hop level. |

ID `0` is the relation-balanced sampling strategy, not hop level 0.

The subset JSON files in `Data/` freeze the examples between runs. Keep the corresponding file if you want to reuse the same examples. If you remove a subset file, the runner will create a new sample; the sampling code does not seed Python's random generator.

## 6. Run one experiment

Make sure the server is ready and the virtual environment is active. From the repository root, run one of:

```bash
python curated_main_clutrr.py 2 0
```

```bash
python curated_main_stepgame.py 2 0
```

These examples run subset 2 with run label 0. Change the first number to another supported subset ID and the second number to a run label. Each runner uses a population of 50 and can run for up to 50 generations, with early stopping at its configured fitness target or 15-hour limit.

Logs and plots are written under `Utils/Logs_<subset-id>_hops_<run-id>/`. This path does not include the dataset name or model name, so preserve or move a previous run's directory before reusing the same subset/run pair for another configuration.

## 7. Run a campaign with `run_all.py`

`run_all.py` launches the selected curated runner sequentially in separate processes. Edit the configuration near the top of `run_all.py` before running it:

```python
SUBSET_RANGE = range(1, 3)
RUN_RANGE = range(0, 3)
WORKER_SCRIPT = "curated_main_stepgame.py"
```

- Set `WORKER_SCRIPT` to `"curated_main_stepgame.py"` for StepGame or `"curated_main_clutrr.py"` for CLUTRR.
- Set `SUBSET_RANGE` to the subset IDs to run. Python's `range` excludes its stop value: the default `range(1, 3)` runs subsets 1 and 2. `range(0, 11)` runs IDs 0 through 10.
- Set `RUN_RANGE` to the run labels. The default `range(0, 3)` runs IDs 0, 1, and 2.

With the checked-in defaults, `run_all.py` performs six StepGame runs: subsets 1 and 2, each with run labels 0, 1, and 2. After editing and saving the configuration, start the campaign from the repository root:

```bash
python run_all.py
```

The supervisor writes progress to `benchmark_supervisor.log`, waits five seconds between workers, and sends a termination signal to the active worker if interrupted with Ctrl+C. A campaign can take a long time because each run may use the full 15-hour limit. Run one experiment first to confirm the server, model, and dataset configuration.

## Checkpoints and repeatability

Both curated runners use the shared `era_checkpoints/` directory. A run resumes the newest checkpoint found there, regardless of dataset, subset, or run ID. Successful runs remove the checkpoint directory during cleanup. If a run was interrupted and you want to start a different experiment from generation 0, remove the stale checkpoint directory from the repository root before starting:

```bash
rm -rf era_checkpoints
```

Subset files preserve the sampled examples, but the evolutionary process is not fully deterministic: run IDs do not set random seeds, and the runners do not seed all random operations. Reproducing a run means matching its runner, model, subset JSON, run configuration, and server settings; it does not guarantee identical generated populations or outputs.
