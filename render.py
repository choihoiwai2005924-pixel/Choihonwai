#!/usr/bin/env python3
"""Config-driven packaging and validation for spatial view renders.

The actual image generation in this project was performed with WorkBuddy
ImageGen. This script makes the run reproducible: it reads the configuration,
validates the source view and generated PNG files, enforces output规格, writes
new versioned files, and records a manifest. It never overwrites inputs or
historical outputs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


class RenderError(RuntimeError):
    pass


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def png_size(path: Path) -> tuple[int, int]:
    if not path.is_file():
        raise RenderError(f"PNG file not found: {path}")
    with path.open("rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise RenderError(f"Not a valid PNG file: {path}")
    return int.from_bytes(header[16:20], "big"), int.from_bytes(header[20:24], "big")


def load_config(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise RenderError(f"Config file not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RenderError(f"Invalid JSON config: {exc}") from exc
    required = {"project", "version", "source_image", "lock_list", "output_dir", "min_long_edge", "renders"}
    missing = sorted(required - set(data))
    if missing:
        raise RenderError(f"Missing config keys: {', '.join(missing)}")
    if not isinstance(data["renders"], list) or not data["renders"]:
        raise RenderError("Config 'renders' must be a non-empty list")
    return data


def resolve(base: Path, value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else base / path


def validate_config(config: dict[str, Any], base: Path) -> tuple[Path, Path, Path, list[dict[str, Any]]]:
    source = resolve(base, config["source_image"])
    lock_list = resolve(base, config["lock_list"])
    output_dir = resolve(base, config["output_dir"])
    if not source.is_file():
        raise RenderError(f"Source image not found: {source}")
    png_size(source)
    if not lock_list.is_file():
        raise RenderError(f"Lock list not found: {lock_list}")

    input_roots = [source.resolve(), lock_list.resolve()]
    renders: list[dict[str, Any]] = []
    for index, item in enumerate(config["renders"], start=1):
        for key in ("type", "raw_image", "projection", "geometry_mode"):
            if key not in item:
                raise RenderError(f"Render #{index} missing key: {key}")
        raw = resolve(base, item["raw_image"])
        input_roots.append(raw.resolve())
        width, height = png_size(raw)
        if max(width, height) < int(config["min_long_edge"]):
            raise RenderError(
                f"{item['type']} long edge {max(width, height)} is below "
                f"{config['min_long_edge']}: {raw}"
            )
        renders.append({**item, "raw_path": raw, "width": width, "height": height, "index": 1})

    resolved_output = output_dir.resolve()
    for input_path in input_roots:
        if resolved_output == input_path or resolved_output in input_path.parents:
            raise RenderError("Output directory must not contain or equal input files")
    return source, lock_list, output_dir, renders


def run(config_path: Path, output_override: Path | None = None, check_only: bool = False) -> dict[str, Any]:
    config = load_config(config_path)
    base = config_path.parent
    if output_override is not None:
        config["output_dir"] = str(output_override)
    source, lock_list, output_dir, renders = validate_config(config, base)

    planned: list[dict[str, Any]] = []
    for item in renders:
        filename = f"{item['type']}_{config['version']}_{item['index']:02d}.png"
        destination = output_dir / filename
        if destination.exists() and not check_only:
            raise RenderError(f"Refusing to overwrite existing output: {destination}")
        planned.append({**item, "output_path": destination, "output_name": filename})

    if check_only:
        return {
            "status": "check_passed",
            "source": str(source),
            "lock_list": str(lock_list),
            "outputs": [item["output_name"] for item in planned],
        }

    output_dir.mkdir(parents=True, exist_ok=False)
    outputs: list[dict[str, Any]] = []
    for item in planned:
        shutil.copyfile(item["raw_path"], item["output_path"])
        width, height = png_size(item["output_path"])
        outputs.append(
            {
                "type": item["type"],
                "projection": item["projection"],
                "geometry_mode": item["geometry_mode"],
                "file": item["output_name"],
                "width": width,
                "height": height,
                "sha256": sha256(item["output_path"]),
                "source_raw": item["raw_path"].relative_to(base).as_posix(),
            }
        )

    manifest = {
        "project": config["project"],
        "version": config["version"],
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "generation_tool": config.get("generation_tool", "unspecified"),
        "source_image": source.relative_to(base).as_posix(),
        "source_sha256": sha256(source),
        "lock_list": lock_list.relative_to(base).as_posix(),
        "lock_list_sha256": sha256(lock_list),
        "min_long_edge": config["min_long_edge"],
        "outputs": outputs,
        "notes": config.get("notes", []),
    }
    manifest_path = output_dir / "run_manifest.json"
    try:
        manifest["_manifest_path"] = manifest_path.relative_to(base).as_posix()
    except ValueError:
        manifest["_manifest_path"] = manifest_path.name
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and package spatial view render outputs.")
    parser.add_argument("--config", default="config.json", help="Path to JSON config")
    parser.add_argument("--output", default=None, help="Override output directory")
    parser.add_argument("--check", action="store_true", help="Validate inputs without writing files")
    args = parser.parse_args()

    config_path = Path(args.config).expanduser().resolve()
    output_override = Path(args.output).expanduser().resolve() if args.output else None
    try:
        result = run(config_path, output_override, args.check)
    except (RenderError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.check:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Created {len(result['outputs'])} outputs")
        for item in result["outputs"]:
            print(f"- {item['file']} ({item['width']}x{item['height']})")
        print(f"Manifest: {result['_manifest_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
