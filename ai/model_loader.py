import tempfile
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

BASE_MODEL = "Qwen/Qwen2.5-3B-Instruct"

ADAPTER_PATH = (
    Path(__file__).parent.parent
    / "models"
    / "aiguard-qwen3b"
)

_model = None
_tokenizer = None


def get_model():
    global _model, _tokenizer

    if _model is not None:
        return _model, _tokenizer

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)

    if torch.cuda.is_available():
        quant_config = BitsAndBytesConfig(load_in_4bit=True)
        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL,
            device_map="auto",
            quantization_config=quant_config,
        )
    else:
        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL,
            device_map=None,
        )

    model = PeftModel.from_pretrained(
        base_model,
        str(ADAPTER_PATH),
    )

    model.eval()

    _model = model
    _tokenizer = tokenizer

    return _model, _tokenizer
