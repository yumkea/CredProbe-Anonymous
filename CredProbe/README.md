## Quick environment setup
Run the following in the project root:
```bash
uv sync
```
This will sync all dependencies.

## Build runtime
Run the following in the `runtime_build` directory:
```bash
docker build -t argus_runtime:0.2.0 .
```
This creates the runtime sandbox image.

## Usage
Run `main_test.py` to start the demo.
