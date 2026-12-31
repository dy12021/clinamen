"""Generate Chinese associations or visual style phrases locally with Clinamen."""
import argparse
import json
import os
import secrets
import subprocess
import sys
import re
from pathlib import Path
from time import perf_counter

from .judge import accepted, text_questions
from .paths import model_dir, device, interpreter, SCRIPTS
from .stylewords import tidy, forbidden
from .source_parts import unrequested_parts
from .sampling import SamplingPolicy

MAX_CANDIDATES = 12


def worker(module, payload, *extra):
    # End each model process before the next one needs VRAM.
    cmd = [interpreter(), "-B", "-X", "utf8", "-m", "clinamen_runtime." + module, *extra]
    timeout = 300
    if module == "associate":
        timeout += 120 * ((payload[0]["n"] - 1) // 4)
    timeout = int(os.getenv("CLINAMEN_TIMEOUT") or timeout)
    if timeout <= 0:
        raise ValueError("CLINAMEN_TIMEOUT must be a positive number of seconds")
    try:
        out = subprocess.run(cmd, cwd=SCRIPTS, input=json.dumps(payload).encode("utf8"),
                             capture_output=True, check=True, timeout=timeout,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        message = (exc.stderr or b"").decode("utf8", errors="replace")[-1600:].strip()
        if isinstance(exc, subprocess.TimeoutExpired):
            detail = f"timed out after {timeout}s. Adjust CLINAMEN_TIMEOUT for slow systems."
        else:
            detail = f"exited with code {exc.returncode} (0x{exc.returncode & 0xffffffff:08X})."
        raise RuntimeError(f"{module} on {device()} {detail} {message}".strip()) from exc
    lines = out.stdout.decode("utf8").strip().splitlines()
    if not lines:
        raise RuntimeError(f"{module} on {device()} returned no result")
    return json.loads(lines[-1])


def local(topic, mode, n, seed, style, avoid, *, adapter=None, **controls):
    base = model_dir("base")
    if not (base / "config.json").is_file():
        raise FileNotFoundError(f"Set CLINAMEN_BASE to a local Qwen3.5-9B-Base directory. Missing {base / 'config.json'}")
    cmd = ["--base", str(base), "--device", device()]
    if adapter:
        for name in ("adapter_config.json", "adapter_model.safetensors"):
            if not (adapter / name).is_file():
                raise FileNotFoundError(f"Missing {adapter / name}. Set CLINAMEN_ADAPTER or use --adapter base.")
        cmd.extend(["--adapter", str(adapter)])
    task = dict(topic=topic, mode=mode, n=n, seed=seed, style=style, avoid=avoid, **controls)
    return worker("associate", [task], *cmd)


def filter_rows(topic, rows, mode, which, state, audit):
    if not rows or not topic or which == "off":
        return rows
    base = model_dir("judge")
    if not (base / "config.json").is_file():
        if which == "text":
            raise FileNotFoundError("Set CLINAMEN_JUDGE_BASE to a local Qwen3.5-9B chat model.")
        state["judge_skipped"] = "not-installed"
        return rows
    try:
        scores = worker("judge", text_questions(topic, rows, mode), str(base), device())
        keep = accepted(scores, len(rows))
    except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired) as exc:
        if which == "text":
            raise
        state["judge_error"] = type(exc).__name__
        return rows
    state.update(JUDGE="qwen-9b-text", vetoes=len(rows)-len(keep))
    audit["scores"] = [
        dict(index=i, usable=scores[2*i], conflict=scores[2*i+1], kept=i in keep)
        for i in range(len(rows))
    ]
    return [rows[i] for i in keep]


def check(rows):
    """Deduplicate idea cues while retaining the first useful bridge."""
    seen = set()
    safe = []
    for item in rows:
        if not isinstance(item, dict) or not isinstance(item.get("word"), str):
            continue
        key = item["word"].strip().casefold()
        if not key or key in seen:
            continue
        seen.add(key)
        row = dict(item)
        if not isinstance(row.get("bridge"), str) or re.search(r"(.{2,6})\1{2,}", row.get("bridge", "")):
            row.pop("bridge", None)
        safe.append(row)
    return safe


def visual_candidates(pool, style, avoid, blocked, props, original=None):
    if not isinstance(pool, list):
        raise ValueError("invalid visual candidates")
    rows = []
    seen = set()
    # Ranking can reorder lines. A short candidate may borrow only its own cue's attribute.
    by_line = {}
    if original:
        for tokens, prop in zip(original, props):
            by_line.setdefault("，".join(tokens), prop)
    for line in pool[:MAX_CANDIDATES]:
        if not isinstance(line, str):
            continue
        tags = tidy("，".join([style, line]), avoid, blocked)
        if len(tags) < 4:
            continue
        if len(tags) == 4:
            extra = [by_line.get(line, "")] if by_line else props
            tags = tidy("，".join(tags + extra), avoid, blocked)[:5]
        signature = frozenset(tags)
        if len(tags) >= 5 and signature not in seen:
            seen.add(signature)
            rows.append(dict(word=tags[0], bridge="，".join(tags[1:])))
    return rows


def save_trace(path, audit, started):
    if path is not None:
        audit["elapsed_seconds"] = round(perf_counter() - started, 4)
        with path.open("x", encoding="utf-8") as f:
            json.dump(audit, f, ensure_ascii=False, indent=2, allow_nan=False)


def run(topic, n, seed=None, *, mode="idea", style="", avoid="",
        no_judge=False, judge_mode="auto", randomness=0.0, cue=None, transfer=None,
        rank=True, strength=0.65, trace=None, cue_source=None, adapter=None,
        rank_min=1, rank_max=None, sampling="weighted", temperature=1.0, top_p=1.0, sampling_scope="cue",
        shots=None, next_scene="", controls=False,
        staging=False, frame_mode="auto", abstraction="auto"):
    """Generate with an isolated local worker and optional text judge."""
    started = perf_counter()
    if mode == "code2video" or mode in ("coding2video", "video") and adapter == "c2v":
        from .c2v_api import run as video_run
        if strength != .65 or cue_source not in (None, "model") or transfer not in (None, "model") or (cue_source and (cue or style)):
            raise ValueError("Invalid Code2Video cue, transfer or memory setting")
        policy = SamplingPolicy(rank_min=rank_min, rank_max=rank_max, sampling=sampling,
                                temperature=temperature, top_p=top_p, randomness=randomness,
                                sampling_scope=sampling_scope)
        return video_run(topic, n, seed, style=style, avoid=avoid, cue=cue, adapter=adapter,
                         shots=shots, controls=controls, next_scene=next_scene, rank=rank,
                         staging=staging, frame_mode=frame_mode, abstraction=abstraction,
                         judge_mode="off" if no_judge else judge_mode, trace=trace, policy=policy)
    if shots is not None or next_scene or controls or staging or frame_mode!="auto" or abstraction!="auto":
        raise ValueError("Shot, staging, abstraction, frame and control flags require --medium code2video")
    mode = "coding2video" if mode == "video" else mode
    visual = mode != "idea"
    if not isinstance(topic, str) or not topic.strip() or mode not in ("idea", "image", "coding2video"):
        raise ValueError("Invalid topic or medium")
    if judge_mode not in ("auto", "text", "off"):
        raise ValueError("Invalid judge mode")
    if type(n) is not int or not 1 <= n <= MAX_CANDIDATES:
        raise ValueError(f"Expected 1 to {MAX_CANDIDATES} candidates")
    if seed is not None and type(seed) is not int:
        raise ValueError("Expected an integer seed")
    policy = SamplingPolicy(rank_min=rank_min, rank_max=rank_max, sampling=sampling,
                            temperature=temperature, top_p=top_p, randomness=randomness,
                            sampling_scope=sampling_scope)
    custom_policy = policy != SamplingPolicy()
    if type(strength) not in (int, float) or not 0 <= strength <= 2 or (visual and strength != 0.65):
        raise ValueError("--memory-strength is for idea only and must be in [0, 2]")
    if sampling_scope in ("output", "all") and strength not in (0.0, 0.65):
        raise ValueError("--sampling-scope output or all disables the idea bias. "
                         "Omit --memory-strength or set it to 0.")
    if cue_source not in (None, "model") or transfer not in (None, "model"):
        raise ValueError("Cue generation and visual transfer use the model. Remove legacy source settings.")
    if not visual and (transfer is not None or not rank):
        raise ValueError("--transfer and --no-rank are for visual tasks only")
    if adapter not in (None, "base", "v1"):
        raise ValueError("Expected --adapter base or v1")
    if cue is not None:
        if not isinstance(cue, str) or not cue.strip() or len(cue.strip()) > 60 or not cue.strip().isprintable() or "<|" in cue:
            raise ValueError("--cue must contain one short, printable phrase")
        cue = cue.strip()
        if cue_source is not None:
            raise ValueError("--cue cannot be combined with --cue-source")
        if custom_policy and sampling_scope in ("cue", "cue_start"):
            raise ValueError("--cue skips automatic cue generation. Use --sampling-scope output or all "
                             "to control subsequent generation.")
    if visual and any(w in style.lower() for w in forbidden(avoid)):
        raise ValueError("Conflicting style constraints")
    if trace is not None:
        trace = Path(trace)
        if trace.exists():
            raise FileExistsError(f"Trace path already exists: {trace}")
        trace.parent.mkdir(parents=True, exist_ok=True)
    if seed is None:
        seed = secrets.randbits(48)
    if no_judge:
        judge_mode = "off"

    words = [cue] * n if cue is not None else None
    controls = policy.as_dict()
    state = dict(ASSOC="off", JUDGE="off", seed=seed, requested=n, **controls,
                 cue_source="manual" if cue else "model",
                 transfer="model" if visual else None, rank=visual and rank,
                 rank_strategy="off", vetoes=0, fallback=False)
    audit = dict(topic=topic, medium=mode, style=style, avoid=avoid, status=state,
                 judge_requested=judge_mode, scores=None)
    rows, pool, attributes = [], [], None
    try:
        adapter = None if adapter == "base" else model_dir("adapter")
        data = local(topic, mode, n, seed, style, avoid, adapter=adapter, words=words,
                     rank=rank, strength=strength, **controls)
        audit["model"] = details = data.get("trace") or {}
        state.update(ASSOC="qwen-9b-base" + ("+lora" if adapter else ""),
                     routing=data.get("routing"), cue_sampling=data.get("cue_sampling"),
                     stage_fallbacks=len(details.get("fallbacks", [])))
        words = data.get("words", words)
        if (not isinstance(words, list) or not 1 <= len(words) <= n
                or not all(isinstance(w, str) and w.strip() for w in words)):
            raise ValueError("No usable cues returned by the local model")
        state["generated"] = data.get("generated_count", len(words))
        if visual:
            attributes = data.get("attributes")
            if (not isinstance(attributes, list) or len(attributes) != len(words)
                    or not all(isinstance(v, str) for v in attributes)):
                raise ValueError("Expected one model attribute per cue")
            pool = data["candidates"][:len(words)]
            if rank:
                state["rank_strategy"] = data.get("rank_strategy", details.get("rank_strategy", "choice-head"))
        else:
            rows = data["items"][:len(words)]
            state.update(memory=data.get("memory"), bridges=sum(bool(r.get("bridge")) for r in rows))
    except Exception as exc:
        state.update(output="empty", association_error=type(exc).__name__)
        audit["selected"] = []
        save_trace(trace, audit, started)
        raise

    audit.update(words=words, attributes=attributes, pool=pool if visual else rows,
                 association_seconds=round(perf_counter() - started, 4))
    if visual:
        blocked = [w for w in words if w.lower() not in (topic+" "+style).lower()]
        parts = unrequested_parts(words, topic+" "+style)
        audit["source_parts_removed"] = [term for term in parts if any(term in line for line in pool)]
        blocked.extend(parts)
        if any(w in topic for w in ("毛绒", "绒毛", "毛毡", "针织")):
            blocked.extend(w for w in ("软胶", "黏土", "塑料", "陶瓷") if w not in topic+style)
        groups = visual_candidates(pool, style, avoid, blocked, attributes, details.get("cleaned"))
    else:
        exclusions = forbidden(avoid)
        groups = [r for r in check(rows)
                  if not any(w in " ".join(str(r.get(k, "")) for k in ("word", "bridge", "source")).lower()
                             for w in exclusions)]
    state["candidates"] = len(groups)
    brief = topic + ("；指定画风 " + style if visual and style else "") + ("；排除 " + avoid if avoid else "")
    before_judge = perf_counter()
    try:
        kept = filter_rows(brief, groups, mode, judge_mode, state, audit)
    except Exception as exc:
        state.update(output="empty", judge_error=type(exc).__name__)
        audit["selected"] = []
        save_trace(trace, audit, started)
        raise
    state["kept"] = len(kept)
    audit.update(cleaned=groups, kept=kept, judge_seconds=round(perf_counter() - before_judge, 4))
    if not visual:
        result = dict(seed=seed, medium=mode, status=state, styles=[], items=kept)
        state["output"] = "items" if any(r.get("bridge") for r in kept) else ("host-cues" if kept else "empty")
        audit["selected"] = kept
    else:
        # A failed request never fabricates substitutes or restores a vetoed candidate.
        tags = [kept[0]["word"], *kept[0]["bridge"].split("，")] if kept else []
        state["output"] = "keywords" if tags else "empty"
        result = dict(medium=mode, keywords=tags, status=state)
        audit["selected"] = tags
    if state["output"] in ("host-cues", "empty"):
        state.update(fallback=True, fallback_reason=(
            "all-vetoed" if groups and not kept else
            "no-usable-candidates" if not kept else "no-bridges"))
    if visual and not groups and judge_mode not in ("auto", "off"):
        state["error"] = "no-usable-candidates"
        save_trace(trace, audit, started)
        raise ValueError("No usable style candidate to evaluate")
    save_trace(trace, audit, started)
    return result


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic", required=True)
    parser.add_argument("--seed", type=int)
    parser.add_argument("-n", type=int, default=3, choices=range(1, MAX_CANDIDATES+1))
    parser.add_argument("--medium", choices=["idea", "image", "video", "coding2video", "code2video"], default="idea")
    parser.add_argument("--shot", action="append", dest="shots", help="append a scene to the Code2Video shot list")
    parser.add_argument("--next-scene", default="", help="transition target after the final shot")
    parser.add_argument("--staging", action="store_true", help="draw a separate spatial cue for setting, blocking and camera")
    parser.add_argument("--frame-mode", choices=["auto","required","off"], default="auto")
    parser.add_argument("--abstraction", choices=["auto","impression02","structure01","original"], default="auto")
    parser.add_argument("--controls", action="store_true", help="request one drawing control per shot")
    parser.add_argument("--style", default="")
    parser.add_argument("--avoid", default="")
    parser.add_argument("--adapter", choices=["base","v1","c2v"], help="v1, base only, or Code2Video art direction")
    sampling = parser.add_argument_group("next-token sampling")
    sampling.add_argument("--rank-min", type=int, default=1,
                          help="first included rank by descending model score (default 1)")
    sampling.add_argument("--rank-max", type=int,
                          help="last included rank (default: full valid vocabulary)")
    sampling.add_argument("--sampling", choices=["weighted", "uniform"], default="weighted",
                          help="temperature-weighted (default) or equal probability within the rank range")
    sampling.add_argument("--temperature", type=float, default=1.0,
                          help="finite positive temperature applied before top-p (default 1)")
    sampling.add_argument("--top-p", type=float, default=1.0,
                          help="retain the shortest prefix reaching this mass within the ranks, 0 < p <= 1 (default 1)")
    sampling.add_argument("--randomness", type=float, default=0.0,
                          help="uniform share in the weighted distribution, 0 to 1 (default 0)")
    sampling.add_argument("--sampling-scope", choices=["cue", "cue_start", "output", "all"], default="cue",
                          help="all cue tokens (default), first cue token, downstream generation or both stages")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--cue", help="reuse one cue in every candidate")
    source.add_argument("--cue-source", choices=["model"], help="open-vocabulary cue generation (default)")
    parser.add_argument("--transfer", choices=["model"], help="extract visual attributes with the model (default)")
    parser.add_argument("--no-rank", action="store_true", help="retain visual generation order")
    parser.add_argument("--memory-strength", type=float,
                        help="idea first-token bias from 0 to 2 (default 0.65, disabled for output and all)")
    parser.add_argument("--trace", type=Path, help="save request and candidates to a new JSON file")
    parser.add_argument("--diagnostics", action="store_true", help="send backend status to stderr only")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--judge", choices=["auto", "text"], default="auto")
    group.add_argument("--no-judge", action="store_true")
    args = parser.parse_args()
    if args.medium != "idea" and args.memory_strength is not None:
        parser.error("--memory-strength is for idea only")
    if args.medium == "idea" and args.transfer is not None:
        parser.error("--transfer is for visual tasks only")
    try:
        result = run(args.topic, args.n, args.seed, mode=args.medium, style=args.style, avoid=args.avoid,
                     no_judge=args.no_judge, judge_mode=args.judge, randomness=args.randomness, cue=args.cue,
                     transfer=args.transfer, rank=not args.no_rank, trace=args.trace,
                     strength=0.65 if args.memory_strength is None else args.memory_strength,
                     cue_source=args.cue_source, adapter=args.adapter,
                     shots=args.shots, next_scene=args.next_scene, controls=args.controls,
                     staging=args.staging, frame_mode=args.frame_mode, abstraction=args.abstraction,
                     rank_min=args.rank_min, rank_max=args.rank_max, sampling=args.sampling,
                     temperature=args.temperature, top_p=args.top_p, sampling_scope=args.sampling_scope)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        parser.error(str(exc))
    if args.diagnostics:
        print(json.dumps(result["status"], ensure_ascii=True), file=sys.stderr)
    if "keywords" in result and not result["keywords"]:
        parser.error("No usable visual candidates (" + result["status"]["fallback_reason"] + ")")
    print("，".join(result["keywords"]) if "keywords" in result else json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
