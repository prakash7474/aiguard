import json
import torch

from ai.model_loader import get_model


def analyze(agent, action, target, project_type="general"):
    model, tokenizer = get_model()

    messages = [
        {"role": "system", "content": "You are AI Guard, a security policy engine. Determine if an action should be BLOCKED, ALLOWED, or WARNED.\n\nRules:\n- BLOCK: sensitive files (.env, .pem, keys, config with secrets)\n- ALLOW: source code, documentation, non-sensitive configs\n- WARN: ambiguous cases, unusual access patterns\n\nReturn JSON with: decision (string), risk_score (0-100), severity (LOW/MEDIUM/HIGH/CRITICAL), reason (string)."},
        {"role": "user", "content": f"AGENT: {agent}\nACTION: {action}\nTARGET: {target}\nPROJECT_TYPE: {project_type}"},
    ]

    prompt = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )

    inputs = tokenizer(prompt, return_tensors="pt")

    inputs = {
        k: v.to(model.device)
        for k, v in inputs.items()
    }

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=100,
            do_sample=False,
        )

    response = tokenizer.decode(
        outputs[0][inputs["input_ids"].shape[1]:],
        skip_special_tokens=True
    )

    try:
        return json.loads(response)
    except Exception:
        return {
            "decision": "WARN",
            "risk_score": 50,
            "reason": response
        }
