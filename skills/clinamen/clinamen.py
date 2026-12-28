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
             memory_strength=0.65, style="", avoid="", trace=None, shots=None, next_scene="", controls=False):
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
               shots=shots, next_scene=next_scene, controls=controls)


def bind_controls(shots, *, style="", avoid="", seed=None, trace=None, **sampling):
    """Request drawing curves for existing shots. Invalid results keep their place as None."""
    from clinamen_runtime.c2v_api import bind_request, execute
    return execute(bind_request(shots, style=style, avoid=avoid, seed=seed, **sampling), trace)


def control_value(curve, value, low=0., high=1.):
    """Interpolate the five-point control at a normalized pose measurement."""
    from clinamen_runtime.c2v_curve import curve_value
    return curve_value(curve, value, low, high)


if __name__ == "__main__":
    main()
