"""Infer elapsed days from one snapshot, using no calendar origin in the search."""
from datetime import datetime
import json
from pathlib import Path
import subprocess
import tempfile

from aryabhatiya import delta, longitude
from canon import BODIES, DAYS, LANKA_EAST
from diagnostics import investigation

ROOT = Path(__file__).resolve().parent
NAMES = BODIES[:7]
SOURCE = ROOT/'evidence/sky_20261228.json'


def elongations(positions):
    return [(x-positions[0])%360 for x in positions[1:]]


def evaluate(elapsed, fraction, targets):
    positions = [longitude(body,elapsed+fraction) for body in NAMES]
    errors = [delta(x-y) for x,y in zip(elongations(positions),targets)]
    return dict(elapsed=elapsed,model_deg=positions,errors_deg=errors,
                worst_deg=max(map(abs,errors)))


def search(binary, targets, residue, fraction, event):
    event('search_input',relative_deg=targets,day_mod_seven=residue,clock_fraction=fraction)
    args = ' '.join(map(str,[residue,fraction,*targets]))
    raw = subprocess.run([binary],input=args,text=True,capture_output=True,check=True)
    result = json.loads(raw.stdout)
    event('native_scan',**result)
    if result['quarter']!=DAYS//4 or result['days']!=len(range(residue,DAYS//4,7)):
        raise ValueError('Incomplete weekday search')
    for test in result['continuous']:
        if sum(test['pruned'])+test['possible'] != (test['cells']+test['windows'])//2:
            raise ValueError('Interval accounting failed')
    candidates = []
    for k,score in result.pop('best'):
        check = evaluate(k,fraction,targets)
        diff = check['worst_deg']-score
        event('rescore',native=score,python_minus_native=diff,**check)
        if abs(diff)>1e-6 or k%7!=residue:
            raise ValueError('Cross-backend mismatch')
        candidates.append(check)
    return dict(result,ranked=candidates)


def run(event):
    source = json.loads(SOURCE.read_text())
    stamp = datetime.fromisoformat(source['utc'].replace('Z','+00:00'))
    observed = [source['degrees'][b] for b in NAMES]
    rounding = [delta(x-source['arcminutes'][b]/60) for b,x in zip(NAMES,observed)]
    event('input',source=source,degree_minus_minute_table=rounding)
    if max(map(abs,rounding)) > .005+1/120:
        raise ValueError('Input tables disagree beyond combined rounding')
    targets = elongations(observed)
    # The first (continuous) search uses neither the weekday nor the clock.
    # The optional grid tests Monday at the model's mean meridian.
    weekday = (2+3*(DAYS//4))%7
    residue = (stamp.weekday()-weekday)%7
    fraction = (stamp.hour/24+LANKA_EAST/360-.25)%1
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp)/'sky'
        subprocess.run(['cc','-std=c11','-O3','-Wall','-Wextra','-Wpedantic',
                        'native/sky_search.c','native/arya.c','-lm','-o',binary],
                       cwd=ROOT,check=True)
        result = search(binary,targets,residue,fraction,event)
        # An arbitrary model day, unrelated to any civil year. A uniform
        # rotation tests invariance to the longitude zero at the same time.
        seed = 12345678
        generated = [(longitude(b,seed+fraction)+37)%360 for b in NAMES]
        event('positive_control',expected_day=seed,rotation_deg=37)
        control = search(binary,elongations(generated),seed%7,fraction,event)
        best = control['ranked'][0]
        if best['elapsed']!=seed or best['worst_deg']>1e-6 or not control['continuous'][0]['possible']:
            raise ArithmeticError('Positive control failed')
    # Only after the searches, compare with the separate historical calculation.
    prior = json.loads((ROOT/'validation/kali_day.json').read_text())
    if prior['date']!=stamp.date().isoformat():
        raise ValueError('Held-out civil date mismatch')
    check = evaluate(prior['elapsed'],fraction,targets)
    event('held_out_calendar',**check)
    return dict(source=source,names=NAMES,relative_deg=targets,weekday_residue=residue,
                fraction=fraction,scan=result,control_day=seed,control=best,calendar=check)


if __name__=='__main__':
    with investigation('planetary_inverse',verses=['I.3–5','I.9–12','III.17–25'],
                       backend='ABH_ROOT native + Python',units='elapsed days, degrees',
                       hypothesis='common day from six directed Sun separations') as log:
        print(json.dumps(run(log),indent=2,ensure_ascii=False))
