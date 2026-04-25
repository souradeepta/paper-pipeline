import subprocess

MODELS = {
    "code":  "qwen2.5-coder:7b",
    "write": "qwen2.5:7b-instruct-q4_K_M",
}


def run_ollama(model: str, prompt: str, timeout: int = 120) -> str:
    result = subprocess.run(
        ["ollama", "run", model, "--nowordwrap"],
        input=prompt,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if result.returncode != 0:
        raise RuntimeError(f"ollama failed: {result.stderr[:200]}")
    return result.stdout.strip()


def is_ollama_available() -> bool:
    try:
        r = subprocess.run(["ollama", "list"], capture_output=True, timeout=5)
        return r.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False
