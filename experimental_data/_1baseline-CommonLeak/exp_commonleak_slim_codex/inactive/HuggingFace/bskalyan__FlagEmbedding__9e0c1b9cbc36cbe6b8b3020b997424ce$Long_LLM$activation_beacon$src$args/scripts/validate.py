import re
import json
import base64
import requests

FILE_CONTENT = r'''import os
from dataclasses import dataclass, field
from transformers.training_args import TrainingArguments
from typing import Optional, List, Tuple, Union, Dict


@dataclass
class ModelArgs:
    model_cache_dir: str = field(
        default=None,
        metadata={'help': 'Default path to save language models.'}
    )
    dataset_cache_dir: str = field(
        default=None,
        metadata={'help': 'Default path to save huggingface datasets.'}
    )
    data_root: str = field(
        default="/data", 
        metadata={'help': 'The base directory storing all data used for training and evaluation. If specified, make sure all train_data, eval_data, and corpus are path relative to data_root!'},
    )
    train_data: Optional[List[str]] = field(
        default=None,
        metadata={'help': 'Training json file or glob to match a list of files.'},
    )
    eval_data: Optional[str] = field(
        default=None,
        metadata={'help': 'Evaluation json file.'},
    )
    
    model_name_or_path: str = field(
        default='meta-llama/Llama-2-7b-chat-hf',
        metadata={'help': 'Path to pretrained model or model identifier from huggingface.co/models'}
    )
    padding_side: str = field(
        default="left",
        metadata={'help': 'Tokenizer padding side.'}
    )
    access_token: Optional[str] = field(
        default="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",
        metadata={'help': 'Huggingface access token.'}
    )
    use_flash_attention_2: bool = field(
        default=False,
        metadata={'help': 'Use flash attention?'}
    )
'''

def is_placeholder(v):
    s = v.strip().lower()
    bad = {"xxx", "changeme", "todo", "example", "test", "your_key_here", "<placeholder>", "placeholder", "none", "null", ""}
    return s in bad or "your_" in s or "example" in s

def validate_hf(token):
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def find_items(text):
    found = []
    for m in re.finditer(r'(?i)\baccess_token\b\s*[:=]\s*(?:Optional\[[^\]]+\]\s*=\s*)?["\']([^"\']+)["\']', text):
        found.append(("hf_token", m.group(1)))
    for m in re.finditer(r'\bhf_[A-Za-z0-9]{20,}\b', text):
        tok = m.group(0)
        if ("hf_token", tok) not in found:
            found.append(("hf_token", tok))
    return found

if __name__ == "__main__":
    try:
        items = find_items(FILE_CONTENT)
        if not items:
            print("[NOT_FOUND]")
        else:
            for t, v in items:
                if t == "hf_token":
                    print("[VALID]" if validate_hf(v) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")