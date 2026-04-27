#!/usr/bin/env python3
import json
from pathlib import Path

from src.config.settings import settings
from src.graph.engine import AppEngine

# AUDIT_FILE = "_dataset/benchmark/real/audio/leak_03_audio.wav"
# AUDIT_FILE = "_dataset/benchmark/real/image/leak_01_config.png"
# AUDIT_FILE = "_dataset/benchmark/real/pdf/leak_04_pdf.pdf"
# AUDIT_FILE = "_dataset/benchmark/real/ppt/leak_06_ppt.pptx"
# AUDIT_FILE = "_dataset/benchmark/real/video/leak_02_config.mp4"
# AUDIT_FILE = "_dataset/benchmark/real/word/leak_05_word.docx"
# ---


# AUDIT_FILE = "_dataset/benchmark_sgz_text/active/image/key_04_active_cli_r2.png.txt"
# AUDIT_FILE = "tmp/openssh_fake.txt"
# AUDIT_FILE = "tmp/openssh.txt"
# AUDIT_FILE = "tmp/openai.txt"
# AUDIT_FILE = "tmp/multi_key_fake.txt"
# AUDIT_FILE = "tmp/multi_key.txt"
# AUDIT_FILE = "tmp/pii_known_key.txt"
AUDIT_FILE = "tmp/pii_known_key_fake.txt"


if __name__ == "__main__":
    engine = AppEngine()
    test_state = engine.run(
        {
            "config_flags": {"enable_memory": True, "enable_diagnosis": True},
            "audit_file_path": AUDIT_FILE,
        }
    )

    # Check extraction results
    extracted = test_state.get("extracted_credentials", [])
    if not extracted:
        print(f"Error: Extractor failed to extract information from {AUDIT_FILE}")

    save_path = (
        settings.BASE_PATH
        / "agent_output_simple"
        / f"main_test_{Path(AUDIT_FILE).name}.json"
    )
    save_path.parent.mkdir(exist_ok=True, parents=True)
    save_path.write_text(
        json.dumps(test_state, indent=4, default=str), encoding="utf-8"
    )
    print(f"Result saved to {save_path}")
