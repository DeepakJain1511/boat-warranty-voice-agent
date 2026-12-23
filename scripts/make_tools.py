"""Write paste-ready tool JSON, with the class key filled in, to tools/ready/ (gitignored)."""
import json

from envfile import ROOT, require


def main():
    key = require("MESA_API_KEY")
    out = ROOT / "tools" / "ready"
    out.mkdir(exist_ok=True)
    files = sorted((ROOT / "tools").glob("*.json"))
    for path in files:
        text = path.read_text(encoding="utf-8").replace("__MESA_API_KEY__", key)
        json.loads(text)  # fail early on broken JSON
        (out / path.name).write_text(text, encoding="utf-8")
        print(f"ready: tools/ready/{path.name}")
    print(f"{len(files)} files written. They contain the key: never commit or share them.")


if __name__ == "__main__":
    main()
