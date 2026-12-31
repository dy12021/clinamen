"""Public Python and CLI entry points for the Clinamen skill."""
from pathlib import Path
import sys

_scripts = str(Path(__file__).resolve().parent / "scripts")
sys.path.insert(0, _scripts)
try:
    from clinamen_runtime.keywords import main, run as _run
finally:
    sys.path.remove(_scripts)


def generate(topic, *, medium="idea", n=3, seed=None, rank_min=1, rank_max=None,
             sampling="weighted", temperature=1.0, top_p=1.0, randomness=0.0, sampling_scope="cue", adapter=None,
             cue=None, cue_source=None, transfer=None, judge="auto", rank=True,
             memory_strength=0.65, style="", avoid="", trace=None, shots=None, next_scene="", controls=False,
             staging=False, frame_mode="auto", abstraction="auto"):
    """Generate locally with open-vocabulary cues or an explicit cue.

    Apply inclusive next-token ranks, temperature and then top_p. Weighted
    sampling mixes the renormalized model distribution with a uniform share
    of weight randomness. Uniform sampling gives every retained rank equal
    probability. The scope is cue (default), cue_start (first token), output
    or all. Output and all disable the idea memory bias. Unset ranks cover
    the full text vocabulary. The rank flag orders visual candidates.
    With medium="code2video" use topic as the first scene, shots for the rest,
    and controls=True to request one measurable drawing control per shot.
    """
    return _run(topic, n, seed, mode=medium, style=style, avoid=avoid,
               judge_mode=judge, rank_min=rank_min, rank_max=rank_max, sampling=sampling,
               temperature=temperature, top_p=top_p, randomness=randomness, sampling_scope=sampling_scope,
               adapter=adapter, cue=cue, cue_source=cue_source,
               transfer=transfer, rank=rank, strength=memory_strength, trace=trace,
               shots=shots, next_scene=next_scene, controls=controls,
               staging=staging, frame_mode=frame_mode, abstraction=abstraction)


def bind_controls(shots, *, style="", avoid="", seed=None, trace=None, **sampling):
    """Request drawing curves for existing shots. Invalid results keep their place as None."""
    from clinamen_runtime.c2v_api import bind_request, execute
    return execute(bind_request(shots, style=style, avoid=avoid, seed=seed, **sampling), trace)


def control_value(curve, value, low=0., high=1.):
    """Interpolate the five-point control at a normalized pose measurement."""
    from clinamen_runtime.c2v_curve import curve_value
    return curve_value(curve, value, low, high)


def review_renders(files, *, recent=(), take=1, diversity=.5, device="cpu", trace=None,
                   layout_limit=.80, head="auto", fixed_layout=False):
    """Compare rendered pixels. 'eye01' replays the pilot. 'eye02' uses the compact visual LoRA.

    'eye02-r8' runs the full rank-8 control retrained on the same new image pairs.
    fixed_layout=True compares surface appearance only when silhouettes must match.
    """
    def paths(items):
        if not isinstance(items, (tuple, list)):
            raise TypeError("Pass a list of local paths")
        return [str(Path(p).resolve(strict=True)) for p in items]
    files, recent = paths(files), paths(recent)
    if head not in ("auto", "eye01", "eye02", "eye02-r8"):
        raise ValueError("Unknown visual preference head")
    if type(fixed_layout) is not bool:
        raise ValueError("fixed_layout must be bool")
    if not 1 <= len(files) <= 48 or len(recent) > 48 or type(take) is not int or not 1 <= take <= len(files):
        raise ValueError("Expected 1..48 renders, <=48 recent renders, and a valid take count")
    if not 0 <= diversity <= 1 or not 0 < layout_limit <= 1 or not (device=="cpu" or (isinstance(device,str) and device.startswith("cuda:") and device[5:].isdecimal())):
        raise ValueError("Invalid diversity or device")
    from clinamen_runtime.render_review import launch
    return launch(dict(files=files, recent=recent, take=take,
        diversity=diversity, device=device, layout_limit=layout_limit, head=head,
        fixed_layout=fixed_layout), trace)



def generate_distinct(topic, *, abstraction="impression02", n=4, **kw):
    return generate(topic, medium="code2video", abstraction=abstraction, n=n, **kw)


def vibe(topic, *, domain, out, n=4, seed=None):
    from clinamen_runtime.vibe import production
    return production(domain, topic, out, seed, n)


if __name__ == "__main__":
    main()
