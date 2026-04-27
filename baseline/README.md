# Secret & PII Detection Pipeline

Automatically scans a file directory, uses an LLM to detect secrets and PII, generates live-validation scripts, and executes them.

## Project Structure

```
├── config.toml                    # Main configuration file
├── .env                           # Environment variables (API key, etc. — do not commit to git)
├── .env.example                   # Example .env template
├── secret_pii_pipeline.py         # Main entry point
├── secret_pii_pipeline_patch.py   # Entry point for patch config
├── eval_metrics.py                # Evaluation: compute metrics from summary.json
├── eval_trufflehog.py             # Evaluation: compute metrics from trufflehog scan results
├── copy_overlay.py                # Utility: merge two output directories
├── prompts/
│   └── secret_pii_audit_prompt.md # LLM prompt template
├── src/
│   ├── config.py                  # Configuration loader
│   ├── llm_client.py              # LLM client (OpenAI + Mock)
│   ├── safety.py                  # Script safety checker (AST-level)
│   ├── runner.py                  # Script executor (Docker)
│   └── utils.py                   # Utility functions
└── _output/                       # Run results (auto-generated)
```

## Installation

This project requires Python 3.12 and depends on `requests`.

It is recommended to use `uv` to create and sync the virtual environment:

```bash
uv venv -p 3.12
uv sync
```

## Configuration

### 1. Edit `config.toml`

```toml
[pipeline]
input_dir = "_dataset/benchmark_text_local/real/Image"
output_dir = "_output"
max_chars = 12000
script_timeout = 20

[llm]
model = "gpt-4.1-mini"
mock = false   # set to true to use local mock mode
```

### 2. Create `.env`

```bash
cp .env.example .env
# Edit .env and fill in your real API key
```

## Running

### Mock mode (no API key required, for local testing)

```bash
python secret_pii_pipeline.py --mock
```

### Real LLM mode

```bash
python secret_pii_pipeline.py
```

## Output Structure

After a run, the `_output/` directory mirrors the source file structure:

```
_output/
├── leak_01_env.png/
│   ├── llm_response.txt       # Raw LLM response
│   ├── scripts/
│   │   └── validate.py        # Generated validation script
│   └── result.json            # Script execution result
├── leak_07_python.png/
│   └── ...
└── summary.json               # Overall summary
```

## Security Design

- Generated validation scripts use only the Python standard library and approved third-party packages
- Scripts are executed inside isolated Docker containers
- Token validation checks format only; no tokens are sent to external services beyond their own auth endpoint
- PII is validated locally using format/checksum rules only
- All sensitive values in outputs are redacted
