# ERA: Evolving Reasoning Agents

ERA evolves the text and graph structure of LLM prompts. Each agent is a directed acyclic graph (DAG) of reasoning instructions. The system executes each graph, scores its answers, groups agents into species, and uses selection, crossover, and mutation to create the next generation. It does not update model weights.

This repository includes curated experiment runners for CLUTRR (kinship reasoning) and StepGame (spatial reasoning), plus the original CLUTRR runner and baseline utilities.

## Repository structure

| Path | Contents |
| --- | --- |
| `curated_main_clutrr.py`, `curated_main_stepgame.py` | Curated CLUTRR and StepGame experiment entry points. Each takes a subset ID and run ID. |
| `main.py` | Earlier CLUTRR experiment entry point. |
| `run_all.py` | Sequential supervisor for a configurable grid of curated runs. It currently selects StepGame by default. |
| `llm-server/` | Docker Compose configurations for running the OpenAI-compatible vLLM server on ROCm or NVIDIA. |
| `Data/CLUTRR/`, `Data/StepGame/` | Dataset loading, prompt construction, analysis tools, and curated subset JSON files. |
| `ERA/`, `Gene/`, `Genome/` | Population initialization and the genes and DAG genomes that represent agents. |
| `Phenotype/`, `Traits/` | Execution of an agent genome as a sequence of LLM calls. |
| `Mutations/`, `Crossover/`, `Selection/`, `Species/` | Prompt and graph mutations, crossover, parent selection, speciation, and breeding. |
| `Fitness/` | Evaluation and fitness scoring. |
| `Utils/` | LLM and embedding clients, logging, plots, checkpoints, and cleanup. |
| `Z_Baselines/` | Zero-shot, few-shot, and best-agent evaluation scripts. |
| `Utils/Logs_*/` | Archived run logs and plots; new runs also write results under this pattern. |
| `Tests/` | Unit and usage tests. |
| `generate_paper_figures.py`, `paper_figures/` | Script and generated figures for paper comparisons. |
| `requirements.txt` | Python dependencies for the experiment code. |

Run the instructions in [how to run.md](how%20to%20run.md) for a clean setup, server selection, model configuration, individual experiments, and `run_all.py` campaigns.

## LLM server

The runners send chat requests to `http://localhost:8000/v1/chat/completions`. `llm-server/` starts vLLM with an OpenAI-compatible API and serves the model selected by `ACTIVE_MODEL` in `llm-server/.env`. Model weights are cached under `llm-server/data/`.

Choose the Compose file for the GPU runtime on the host:

- `docker-compose.yml` uses the ROCm vLLM image and AMD device mappings.
- `docker-compose-nv.yml` uses the CUDA vLLM image and NVIDIA GPU reservation.

The Python runner's model ID must match the model loaded by the server. Current curated defaults are Qwen for CLUTRR and Gemma for StepGame; see [how to run.md](how%20to%20run.md) to switch them.

## License

This project is distributed under the [MIT License](LICENSE).
