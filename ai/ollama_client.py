#!/usr/bin/env python3
"""
Ollama client wrapper
Local-only AI backend for AI Guard
"""

from typing import List, Dict, Optional
import requests

try:
    import ollama
except Exception:
    ollama = None


class OllamaClient:
    def __init__(self, model: str = "llama3.1", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url.rstrip("/")

    def chat(self, messages: List[Dict], stream: bool = False) -> str:
        if ollama is not None:
            response = ollama.chat(model=self.model, messages=messages)
            return response["message"]["content"]

        url = f"{self.base_url}/api/chat"
        payload = {"model": self.model, "messages": messages, "stream": stream}
        if not stream:
            r = requests.post(url, json=payload, timeout=120)
            r.raise_for_status()
            data = r.json()
            return data["message"]["content"]

        r = requests.post(url, json=payload, stream=True, timeout=120)
        r.raise_for_status()
        out = []
        for line in r.iter_lines():
            if not line:
                continue
            chunk = line.decode("utf-8")
            if '"content":' in chunk:
                try:
                    import json
                    data = json.loads(chunk)
                    out.append(data.get("message", {}).get("content", ""))
                except Exception:
                    pass
        return "".join(out)

    def generate(self, prompt: str, stream: bool = False) -> str:
        if ollama is not None:
            response = ollama.generate(model=self.model, prompt=prompt)
            return response["response"]

        url = f"{self.base_url}/api/generate"
        payload = {"model": self.model, "prompt": prompt, "stream": stream}
        if not stream:
            r = requests.post(url, json=payload, timeout=120)
            r.raise_for_status()
            return r.json()["response"]

        r = requests.post(url, json=payload, stream=True, timeout=120)
        r.raise_for_status()
        out = []
        for line in r.iter_lines():
            if not line:
                continue
            try:
                import json
                data = json.loads(line.decode("utf-8"))
                out.append(data.get("response", ""))
            except Exception:
                pass
        return "".join(out)
