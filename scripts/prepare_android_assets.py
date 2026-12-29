#!/usr/bin/env python3
"""Gera assets/android-files.json, lido por backend.AndroidBootstrapState."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (pasta no repositorio, caminho dentro do APK) - igual aos <assets> do Project.xml.
# assets/embed vai embutido no binario e assets/videos fica fora no Android.
# assets/fonts fica de fora: Assets.getBytes falha com "Invalid Cast" em fontes.
SOURCES = [
    ("assets/shared", "assets/shared"),
    ("assets/songs", "assets/songs"),
    ("assets/week_assets", "assets"),
    ("assets/translations", "assets"),
]


def main():
    files = {}
    for source, target in SOURCES:
        base = ROOT / source
        if not base.is_dir():
            raise SystemExit(f"Pasta ausente: {source}")
        for path in sorted(base.rglob("*")):
            relative = path.relative_to(base)
            if not path.is_file() or any(p.startswith(".") for p in relative.parts):
                continue
            key = f"{target}/{relative.as_posix()}"
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if files.get(key, digest) != digest:
                raise SystemExit(f"Dois arquivos diferentes viram o mesmo caminho: {key}")
            files[key] = digest

    entries = [{"path": k, "sha256": v} for k, v in sorted(files.items())]
    version = hashlib.sha256(json.dumps(entries).encode()).hexdigest()
    output = ROOT / "assets/android-files.json"
    output.write_text(json.dumps({"version": version, "files": entries}), encoding="utf-8")
    print(f"{len(entries)} arquivos listados em {output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
