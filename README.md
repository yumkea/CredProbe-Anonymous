# CredProbe

`CredProbe` is the anonymous repository for the paper *CredProbe: An Agent Team System for Active Verification of Multimodal Leaked Credentials*.

This project focuses on the detection and active verification of multimodal leaked credentials. Unlike methods that rely only on static pattern matching or text classification, CredProbe goes one step further after identifying candidate secrets / PII: it generates validation scripts, executes them in an isolated sandbox, and derives `VALID`, `INVALID`, or other fine-grained conclusions from execution results. This allows the system to distinguish between credentials that merely look plausible and credentials that can be actively verified.

## Repository Structure

```text
.
├── CredProbe/                 # Main system: Agent Team workflow and sandbox execution
├── baseline/                  # Baseline implementation
├── benchmark/                 # Curated benchmark datasets
├── benchmark_make/            # Multimodal data generation and consistency checking scripts
├── multimodal_processor/      # Optional standalone multimodal extraction service
├── visual_scripts/            # Paper figures and statistics scripts
├── experimental_data/         # Experimental outputs and intermediate results
└── README.md
```

The main directories are organized as follows.

- `CredProbe/`
  Core system code, including configuration, prompts, graph workflow, sandbox executor, memory module, and the example entry point `main_test.py`.

- `baseline/`
  Reference baseline implementation for Secret / PII detection and verification experiments.

- `benchmark/`
  Multimodal benchmark samples used in the paper. The currently visible top-level datasets include `MultiSecretBench/` and `Derivatives_of_Commonleak/`.

- `benchmark_make/`
  Scripts for generating leaked samples in image, video, audio, PDF, Word, PPT, and code formats, together with consistency checking utilities to ensure that secrets match their annotations.

- `multimodal_processor/`
  An independent FastAPI-based multimodal service that can provide OCR, video text extraction, audio transcription, and unified file extraction for the main system or other scripts.

- `visual_scripts/`
  Scripts for the paper's statistical analysis and figures, including main results, ablation studies, stability analysis, and Learner analysis.

- `experimental_data/`
  Experimental outputs, intermediate records, and partial analysis results.

## Method Overview

The main workflow is defined in `CredProbe/src/graph/topology.py`. Its core nodes are:

1. `Extractor`
Converts the input file into analyzable textual context and extracts candidate credentials or sensitive information.

2. `CredentialDispatcher`
Dispatches multiple candidates from the same file one by one to avoid state confusion in multi-credential cases.

3. `Generator`
Generates validation scripts and dependency installation commands for the current credential. When local memory matches are available, it preferentially reuses existing recipes.

4. `Runner`
Executes validation scripts inside an isolated Docker environment and records stdout, stderr, and execution status.

5. `Fixer`
Analyzes failures when script execution does not succeed and automatically repairs the code or dependency environment, forming a self-correction loop.

6. `Learner`
Abstracts successful validation procedures into reusable templates and writes them into the local memory store for future reuse on similar credentials. 

Overall, CredProbe does not simply decide whether something looks like a credential. It aims to provide an executable, observable, and reusable verification process.

## Quick Start

The following steps are primarily for the `CredProbe/` main system.

1. Install dependencies

Run the following in the `CredProbe/` directory:

```bash
uv sync
```

2. Configure environment variables

Use `CredProbe/.env.example` as a reference to provide the required API keys, and update the model names, URLs, and environment variable names in `CredProbe/config/config.toml` as needed.

3. Build the sandbox image

Run the following in the `CredProbe/runtime_build/` directory:

```bash
docker build -t argus_runtime:0.2.0 .
```

4. Run the example

Run the following in the `CredProbe/` directory:

```bash
python main_test.py
```

You can change `AUDIT_FILE` in `main_test.py` to point to different sample files. The run will produce structured JSON results.

## Baseline

`baseline/` provides a relatively direct Secret / PII detection and verification pipeline. Its basic process is:

1. Scan files in the input directory
2. Use an LLM to identify candidate secrets / PII
3. Generate validation scripts
4. Execute the scripts in Docker
5. Summarize the results and write `summary.json`

This module serves as the reference implementation for comparison experiments. See `baseline/README.md` for more details.

## Benchmark and Data Generation

The benchmark-related contents in this repository are divided into two parts.

### 1. Provided datasets

`benchmark/` currently includes:

- `MultiSecretBench/`
- `Derivatives_of_Commonleak/`

These datasets cover multiple modalities and credential types, and can be used for detection and verification experiments.

### 2. Data generation and verification scripts

`benchmark_make/` provides multimodal sample generation and consistency checking utilities.

In particular:

- `main.py` generates leaked samples in image, video, audio, PDF, Word, and PPT formats
- `verify_dataset.py` checks whether the embedded secrets are consistent with the annotations

This part of the repository mainly supports benchmark construction and data integrity verification.

## Optional Multimodal Processing Service

`multimodal_processor/` provides an independent FastAPI service for multimodal text extraction. Its main capabilities include:

- Image OCR
- Two-stage OCR refinement
- Video frame OCR and deduplication
- Audio transcription
- Unified extraction for PDF / Word / PPT / text inputs

Relevant files include:

- `multimodal_processor/server.py`
- `multimodal_processor/server_config.toml`
- `multimodal_processor/API.md`

This component has relatively heavy dependencies, including vision models, OCR, ASR, and GPU configuration, and is best deployed separately in an environment with the required compute resources.

## Experimental Results and Visualization

`visual_scripts/` and `experimental_data/` store the paper's analysis scripts, intermediate statistics, and output files, covering:

- Dataset statistics
- Main result comparisons
- Ablation studies
- Runtime environment construction and repair analysis
- Repeated-run stability analysis
- Learner cold-start / warm-start analysis

These directories can be used to reproduce figures or understand how the results in the paper were derived.

## Anonymity Notice

This is an anonymized repository version prepared for paper submission
