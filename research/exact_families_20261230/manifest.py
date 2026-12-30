"""Write MANIFEST.json with SHA-256 hashes of every study file except itself and tests.txt."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = {"MANIFEST.json", "results/tests.txt"}


def main():
    files = {}
    for path in sorted(HERE.rglob("*")):
        rel = path.relative_to(HERE).as_posix()
        if path.is_file() and "__pycache__" not in rel and rel not in SKIP:
            files[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    out = {"study": "exact_families_20261230", "base_commit": "00d4f97",
           "protocol_commits": {"PROTOCOL.md": "7a3fdc6", "PROTOCOL_E7.md": "1e394ec"},
           "files": files}
    (HERE / "MANIFEST.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(len(files), "files hashed")


if __name__ == "__main__":
    main()
