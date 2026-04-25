from pathlib import Path
import subprocess
import os
import time
from typing import Optional


def ask_ollama(user_message: str, prompt_path: str = "prompt.txt", timeout: int = 300, attempts: int = 4) -> str:
    """
    Load `prompt.txt`, combine with `user_message`, and call Ollama via subprocess:
    `ollama run llama3`.

    This function will retry up to `attempts` times on timeout with exponential backoff.
    Returns the model output as a string, or an error message prefixed with [Error].
    """
    p = Path(prompt_path)
    if not p.exists():
        return "[Error] prompt.txt not found in project directory."

    system_prompt = p.read_text(encoding="utf-8")
    combined = f"{system_prompt}\n\nUser: {user_message}\n"

    # Allow overriding timeout via environment variable
    try:
        env_timeout = int(os.environ.get("OLLAMA_TIMEOUT", "0"))
        if env_timeout > 0:
            timeout = env_timeout
    except Exception:
        pass

    cmd = ["ollama", "run", "llama3.2:1b"]

    log_path = Path("ollama_error.log")
    last_err = None
    for attempt in range(1, attempts + 1):
        try:
            proc = subprocess.run(
                cmd,
                input=combined,
                text=True,
                encoding="utf-8",
                errors="replace",
                capture_output=True,
                timeout=timeout,
            )

            if proc.returncode != 0:
                stderr = proc.stderr.strip() or "<no stderr>"
                # log stderr for diagnostics
                try:
                    log_path.write_text(f"[{time.asctime()}] returncode={proc.returncode}\n{stderr}\n\n", encoding="utf-8",)
                except Exception:
                    pass
                return f"[Ollama error] returncode={proc.returncode}: {stderr}"

            # successful run
            # optionally log any stderr warnings
            if proc.stderr:
                try:
                    with log_path.open("a", encoding="utf-8") as fh:
                        fh.write(f"[{time.asctime()}] warning/stderr:\n{proc.stderr}\n\n")
                except Exception:
                    pass

            return proc.stdout.strip()

        except FileNotFoundError:
            return "[Error] Ollama CLI not found. Ensure `ollama` is installed and on PATH."
        except subprocess.TimeoutExpired:
            last_err = "[Error] Ollama call timed out."
            # log timeout
            try:
                with log_path.open("a", encoding="utf-8") as fh:
                    fh.write(f"[{time.asctime()}] timeout after {timeout}s on attempt {attempt}\n\n")
            except Exception:
                pass
            # exponential backoff before retrying
            if attempt < attempts:
                wait = 2 ** attempt
                time.sleep(wait)
                continue
            else:
                return last_err
        except Exception as e:
            last_err = f"[Error] {e}"
            break

    return last_err or "[Error] Unknown failure calling Ollama"


if __name__ == "__main__":
    import sys

    message = " ".join(sys.argv[1:]) or "Generate a short marketing test output."
    print(ask_ollama(message))
