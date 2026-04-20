import os
import requests
import json

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODELS_URL = os.getenv("OLLAMA_MODELS_URL", "http://localhost:11434/api/models")
PREFERRED_MODELS = [
    "qwen2.5:3b"
]

_selected_model = None


def _select_ollama_model():
    global _selected_model
    if _selected_model is not None:
        return _selected_model

    env_model = os.getenv("OLLAMA_MODEL")
    if env_model:
        _selected_model = env_model
        return _selected_model

    try:
        response = requests.get(OLLAMA_MODELS_URL, timeout=5)
        response.raise_for_status()
        data = response.json()
        available = [entry.get("name") for entry in data if isinstance(entry, dict)]
    except Exception as exc:
        print(f"⚠️ Could not query Ollama models: {exc}")
        available = []

    for model in PREFERRED_MODELS:
        if model in available:
            _selected_model = model
            break

    if _selected_model is None:
        _selected_model = PREFERRED_MODELS[0]

    if available:
        print(f"Using Ollama model: {_selected_model}")
    else:
        print(f"Using default Ollama model: {_selected_model} (model list unavailable)")

    return _selected_model


def generate_circuit(prompt):
    system_prompt = """
You are an electronics design assistant.

STRICT RULES:
- Output ONLY valid JSON
- No explanation
- Use this format:

{
  "components": [
    {"ref": "R1", "value": "10k", "type": "resistor"}
  ],
  "connections": [
    ["R1.1", "VCC"]
  ]
}
"""

    full_prompt = system_prompt + "\nUser Request:\n" + prompt
    model_name = _select_ollama_model()

    response = requests.post(OLLAMA_URL, json={
        "model": model_name,
        "prompt": full_prompt,
        "stream": False,
        "options": {"temperature": 0.2}
    })

    if response.status_code != 200:
        print(f"⚠️ Ollama request failed: {response.status_code} {response.reason}")
        try:
            error_data = response.json()
            print(error_data)
            if response.status_code == 404 and isinstance(error_data, dict):
                model_error = error_data.get("error") or error_data.get("detail")
                if model_error and "model" in model_error:
                    print("⚠️ Model not found. Set OLLAMA_MODEL to an installed model or install one of the preferred models.")
        except ValueError:
            print(response.text)
        return None

    data = response.json()
    text = None

    if isinstance(data, dict):
        if "response" in data:
            text = data["response"]
        elif "results" in data and data["results"]:
            first_result = data["results"][0]
            if isinstance(first_result, dict) and "content" in first_result:
                text = first_result["content"]
        elif "output" in data:
            text = data["output"]

    if text is None:
        print("⚠️ Unexpected Ollama response format:", data)
        return None

    try:
        return json.loads(text)
    except ValueError:
        print("⚠️ Invalid JSON from model:\n", text)
        return None