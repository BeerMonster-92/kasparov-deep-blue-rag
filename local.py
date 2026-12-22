import os
import subprocess
import sys
import time
from contextlib import ExitStack


import httpx

os.environ["RAG_CONFIG"] = "local.env"
from dotenv import load_dotenv

load_dotenv("local.env", override=True)


def start(stack, name, port, model, options):
    url = f"http://127.0.0.1:{port}/health"
    log = stack.enter_context(open(f".venv/{name}.log", "w"))
    command = [
        ".venv/llama/llama-server.exe", "-m", f".venv/{name}.gguf", "--port", str(port),
        "-a", os.environ[model], "-c", "4096", "-np", "1", "-t", "1", "-tb", "1", *options
    ]
    process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
    stack.callback(process.terminate)
    for _ in range(90):
        if process.poll() is not None:
            break
        try:
            if httpx.get(url, trust_env=False).is_success:
                return
        except httpx.ConnectError:
            pass
        time.sleep(1)
    raise RuntimeError(f"Не удалось запустить модель. См. {log.name}")


if __name__ == "__main__":
    with ExitStack() as stack:
        start(stack, "emb", 18001, "EMBEDDING_MODEL", ["--embedding", "--pooling", "last"])
        start(stack, "chat", 18000, "LLM_MODEL", [])
        script = sys.argv[1] if len(sys.argv) > 1 else "ask.py"
        if script not in ("ask.py", "build_index.py", "experiment.py"):
            raise ValueError(script)
        subprocess.run([sys.executable, script], check=True)


