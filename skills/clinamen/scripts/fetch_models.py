"""Install or verify pinned Clinamen models. Add --code2video for the full film pipeline."""
import argparse
import hashlib
import http.client
import os
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from clinamen_runtime.paths import ADAPTER_SHA256, model_dir
from clinamen_runtime.c2v_paths import CHECKS, RELEASE


HUBS = {
    "hf": ("https://huggingface.co", "641267280e8641ddcc70365a45b702d8396a37bf", "main"),
    "ms": ("https://modelscope.cn/models", "eec092c3ce840f6aff1798f684469f600f8793f0", "master"),
}
REPOS = {"base": "unsloth/Qwen3.5-9B-Base", "adapter": "dy12021/Clinamen-9B-LoRA"}
# Public bytes, independent of the chosen mirror. No repository code is fetched.
FILES = {
    "base": [
        ("config.json", 2898, "73c63b9f0605ad25eee3907871febd25483d71819da73ac23b3a5940a27e0e42"),
        ("generation_config.json", 146, "d36c6ca18491148f6d5cd7fe489caabd1372640955b36d2025f909be5d27e3d4"),
        ("tokenizer_config.json", 1169, "f2a32e46427ce5d30e7bab5381fe7d41f0b2416b48675df06f57624163e8f86f"),
        ("tokenizer.json", 19989343, "87a7830d63fcf43bf241c3c5242e96e62dd3fdc29224ca26fed8ea333db72de4"),
        ("model.safetensors.index.json", 69253, "941305ff9f77551e145a6cea976ef456cd5cb208cbece99f168376c752fcf96c"),
        ("model-00001-of-00004.safetensors", 4942706120, "c5558737d7d63597e847fb89686348ad6d6228516ffc2b3f28d90ab8560f2f94"),
        ("model-00002-of-00004.safetensors", 4987757928, "550e737bb80dcf1351cddb462dba69f0a60711c62cca1dbbcb2d7153b82e2e3c"),
        ("model-00003-of-00004.safetensors", 4954810240, "eeb45e23ab786ead28f7998351b70163363fa3201dc61e25b19438fcd7c16da6"),
        ("model-00004-of-00004.safetensors", 3934446832, "2d873ed9ac8be7c2dc88376a7273070ce44661c76fe703f6d9ded31af4f09ffa"),
    ],
    "adapter": [
        ("adapter_config.json", 1147, "426d1da1bfd3d62fe9074758c0c7441f254e58cec289709abc553844ee006eef"),
        ("adapter_model.safetensors", 18164648, ADAPTER_SHA256),
    ],
}


for key in ("judge", "art", "bind"):
    FILES[key] = [(name, size, h) for name, (size, h) in CHECKS[key]["files"].items()]


def source_url(role, name, source):
    hub, base_rev, adapter_rev = HUBS[source]
    if role in ("art", "bind"):
        return f"{RELEASE}/{role}-{name}"
    if role == "judge":
        model = CHECKS["judge"]
        return f"{hub}/{model['repo']}/resolve/{model[source]}/{name}"
    revision = base_rev if role == "base" else adapter_rev
    return f"{hub}/{REPOS[role]}/resolve/{revision}/{name}"


def roles_for(code2video=False, adapter_only=False, base_only=False):
    bases = ("base", "judge") if code2video else ("base",)
    adapters = ("adapter", "art", "bind") if code2video else ("adapter",)
    return (() if adapter_only else bases) + (() if base_only else adapters)


def verify(path, size, digest):
    if not path.is_file() or path.stat().st_size != size:
        raise ValueError(f"Missing file or size mismatch: {path}")
    with path.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch: {path}. Check the file before retrying.")


def stream(url, part, size):
    offset = 0
    if part.is_symlink() or part.exists():
        if part.is_symlink() or not part.is_file() or part.stat().st_nlink != 1:
            raise ValueError(f"Refusing to write to {part}")
        offset = part.stat().st_size
    if offset >= size:
        return
    headers = {"Accept-Encoding": "identity", "User-Agent": "Clinamen-v1"}
    if offset:
        headers["Range"] = f"bytes={offset}-"
    with urlopen(Request(url, headers=headers), timeout=120) as response:
        expected = f"bytes {offset}-{size-1}/{size}"
        if offset and (response.status != 206 or response.headers.get("Content-Range") != expected):
            raise ValueError(f"Resume unsupported. Try the other mirror or move {part} before retrying.")
        if not offset and response.status != 200:
            raise ValueError(f"Unexpected HTTP status {response.status} for {part.name}")
        with part.open("ab" if part.exists() else "xb") as dst:
            report = offset + (256 << 20)
            while block := response.read(1 << 20):
                offset += len(block)
                if offset > size:
                    raise ValueError(f"Response too large for {part.name}")
                dst.write(block)
                if offset >= report:
                    print(f"  {offset/size:.0%}  {offset:,} / {size:,} bytes", flush=True)
                    report = offset + (256 << 20)
            if offset != size:
                raise ConnectionError("Short response")


def download(url, dest, size, digest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(f".{dest.name}.{digest[:12]}.part")
    for attempt in range(3):
        try:
            stream(url, part, size)
            break
        except (HTTPError, URLError, ConnectionError, TimeoutError, http.client.HTTPException) as exc:
            code = getattr(exc, "code", None)
            if attempt == 2 or (code and code < 500 and code not in (408, 429)):
                raise RuntimeError(f"{dest.name}: {type(exc).__name__} {code or ''}. Retry or use the other mirror.") from None
            time.sleep(2 ** attempt)
    verify(part, size, digest)
    # Publish atomically without replacing a file that appeared during download.
    if os.name == "nt":
        part.rename(dest)
    else:
        os.link(part, dest)
        part.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=HUBS, default="hf", help="hf = Hugging Face, ms = ModelScope")
    parser.add_argument("--check", action="store_true", help="verify local files offline without writing")
    parser.add_argument("--code2video", action="store_true",
                        help="also install Qwen3.5-9B and both Code2Video adapters from the GitHub release")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--adapter-only", action="store_true", help="skip the base model")
    group.add_argument("--base-only", action="store_true", help="skip the adapter")
    args = parser.parse_args()
    roles = roles_for(args.code2video, args.adapter_only, args.base_only)
    if len(set(map(model_dir, roles))) != len(roles):
        raise ValueError("Use a separate directory for each backbone and adapter.")
    missing = []
    # Check every existing file before making network requests.
    for role in roles:
        folder = model_dir(role)
        print(f"{role}: {folder}", flush=True)
        for name, size, digest in FILES[role]:
            dest = folder / name
            if args.check or dest.is_symlink() or dest.exists():
                verify(dest, size, digest)
                print(f"Verified {name}", flush=True)
            else:
                url = source_url(role, name, args.source)
                missing.append((url, dest, size, digest))
    for url, dest, size, digest in missing:
        print(f"Fetching {dest.name} ({size:,} bytes)", flush=True)
        download(url, dest, size, digest)
        print(f"Verified {dest.name}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as exc:
        sys.exit(f"Clinamen: {exc}")
