"""Generate a narrative plan using a locally running Ollama model."""
import argparse
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="llama3.2", help="Installed local Ollama model")
    args = parser.parse_args()
    try:
        prompt = Path("city_prompt.txt").read_text(encoding="utf-8")
        payload = json.dumps({"model": args.model, "prompt": prompt, "stream": False}).encode("utf-8")
        request = urllib.request.Request(
            "http://localhost:11434/api/generate", data=payload,
            headers={"Content-Type": "application/json"}, method="POST"
        )
        with urllib.request.urlopen(request, timeout=300) as response:
            result = json.load(response)
        answer = result.get("response", "").strip()
        if not answer:
            raise ValueError("The model returned no text")
        Path("ai_plan.txt").write_text(answer + "\n", encoding="utf-8")
        print(answer)
        print("\nSaved ai_plan.txt")
    except (OSError, ValueError, urllib.error.URLError) as exc:
        print(f"Generation failed: {exc}", file=sys.stderr)
        print("Run the C++ app first, start Ollama, and install the selected model.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
