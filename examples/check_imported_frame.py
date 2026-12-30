"""Actual browser positive/negative test for an imported whole-frame direction.
No model, credentials or network required; install the optional film renderer.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/clinamen/scripts'))
from clinamen_film import start, stage, accept, bridge
from clinamen_film.job import read
from clinamen_film.render import run


def check(root):
    job = root / 'fan'
    source = ROOT / 'examples/fan'
    options = read(source / 'options.json')
    choice = next(row for row in options['directions'] if row['index'] == 1)
    for shot in choice['shots']:
        shot['frame_direction'] = dict(
            layout='fan across the frame', shape='folded fan panels',
            color='dark ground with warm highlights', motion='open once',
            implementation='panel edges and fan markings')
    start(job, 'Imported comparison using the published fan demo',
          width=960, height=540, seconds=6, fps=24, plan=options, choice=1)
    candidate = stage(job, source / 'material.json', sheet=True)
    accept(job, candidate['candidate'])
    assert run(job, 'proof')['checks']
    report = read(job / 'review/checks.json')
    assert report['pass_checks']
    samples = report['shots'][0]['whole_frame']
    assert len(samples) == 3 and all(row['peak'] > 0 for row in samples)
    assert (job / 'review/whole.jpg').is_file()
    packet = bridge.packet(job, phase='critic', text_only=False)
    assert [row['name'] for row in packet['images']] == [
        'frames.jpg', 'style.jpg', 'whole.jpg']
    print('Positive: whole-frame comparison and the critic image verified.')
    # A deliberate failure with the same input and disabled comparison switch.
    scene = job / 'scene.js'
    original = scene.read_text('utf8')
    bad = original.replace('if(f.plain){', 'if(false){')
    assert bad != original
    scene.write_text(bad, encoding='utf8')
    try:
        run(job, 'proof')
    except RuntimeError:
        report = read(job / 'review/checks.json')
        assert not report['pass_checks']
        assert all(row['peak'] == 0 for row in report['shots'][0]['whole_frame'])
        assert report['errors']
        print('Negative: an ignored comparison switch is rejected.')
    else:
        raise AssertionError('Missing whole-frame difference was incorrectly accepted')


if __name__ == '__main__':
    with TemporaryDirectory(prefix='clinamen-frame-proof-') as folder:
        check(Path(folder))
