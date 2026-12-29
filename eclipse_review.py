"""Eclipse witnesses. Keep catalogue dates, native phases and printed values separate."""
from fractions import Fraction
from math import atan, degrees

from aryabhatiya import Engine
import canon as c
from gola import solar_day


# Siddhāntadīpikā ad Mahābhāskarīya V.77, Kuppanna Sastri p.331.
# Normalized number words, units first. The group manu occupies two places.
NUMBERS = dict(adri=7, abdhi=4, ṣaṭ=6, pañca=5, bāṇa=5, aṅga=6, eka=1,
               rāma=3, randhra=9, yama=2, prāṇa=5, śaśin=1, veda=4,
               rasa=6, akṣi=2, iṣu=5, śītāṃśu=1, manu=14, candra=1,
               tri=3, kha=0, indu=1)
# NASA Five Millennium Catalog, LE1401-1500, umbral magnitude at maximum
LUNAR = (
    ('82', 'adri abdhi ṣaṭ pañca bāṇa aṅga eka', '15 at ingress, 2 at release', 'LE08279', 1.2331),
    ('83', 'rāma randhra yama prāṇa bāṇa ṣaṭ śaśin', 'Unseen', 'LE08277', -0.1089),
    ('84', 'veda randhra rasa akṣi iṣu rasa śītāṃśu', 'Slight', 'LE08260', 0.0362),
    ('85a', 'manu aṅga abdhi iṣu ṣaṭ candra', 'Total', 'LE08272', 1.0683),
    ('85b', 'tri kha abdhi tri iṣu rasa indu', 'Total', 'LE08264', 1.1971),
)


def asvattha():
    """Grahaṇamaṇḍana 14–15 projected onto the engine meridian."""
    east = c.LANKA_EAST-360*18/3240
    lat = degrees(atan((2+18/60)/12))
    return lat,east


def windows(epoch, event):
    """Test the sunset hypothesis against both adjacent nights at the selected epoch."""
    engine = Engine()
    lat,east = asvattha()
    origin = epoch['single_daylight_candidate']-.5
    event('eclipse_windows', source='Grahaṇamaṇḍana 14–15, 25b–30, AB IV.38',
          east_deg=east, latitude_deg=lat, jd_ut_origin=origin, jd_ut_engine=c.EPOCH_UT,
          expected='greatest eclipse in preceding night for LE, same daylight for SE')
    rows = []
    for r in epoch['comparisons']:
        k = r['kali']
        lunar = r['id'].startswith('LE')
        def horizon(n):
            return {v['event']: v['jd_ut']-c.EPOCH_UT-k
                    for v in solar_day(engine,k+n,lat,east)['events']}
        day = horizon(0)
        start, end = ((horizon(-1)['sunset'],day['sunrise']) if lunar
                      else (day['sunrise'],day['sunset']))
        maximum = origin-c.EPOCH_UT+r['catalogue_minus_record_days']+r['ut_seconds']/86400
        phase, = engine.events(k-3,k+3,target=180 if lunar else 0)
        native = phase['ahargana']-k
        row = dict(id=r['id'], k=k, start_h=start*24, end_h=end*24,
                   maximum_h=maximum*24, native_h=native*24, phase_minus_max_h=(native-maximum)*24,
                   inside=start <= maximum < end, native_inside=start <= native < end)
        if lunar:
            row['following_night'] = day['sunset'] <= maximum < horizon(1)['sunrise']
        rows.append(row)
        event('window_hours_from_k', reference=r, **row)
    words = []
    for verse, names, report, target, mag in LUNAR:
        groups = [NUMBERS[name] for name in names.split()]
        count = int(''.join(map(str,reversed(groups))))
        match, = (r for r in rows if r['id']==target)
        event('day_numerals', source='Siddhāntadīpikā p.331', verse=verse, groups=groups,
              expected=match['k'], decoded=count, delta=count-match['k'])
        if count != match['k']:
            raise ValueError(f'Count mismatch at {verse}')
        words.append(dict(verse=verse,names=names,groups=groups,k=count,report=report,
                          id=target,umbral_magnitude=mag))
    return dict(latitude=lat,east=east,windows=rows,words=words)


def diameters(event):
    """Exact yojana and arcminute arithmetic before display rounding."""
    earth, sun, moon = c.EARTH_D,c.SUN_D,c.MOON_D
    s,m = 459585,34377
    length = Fraction(s*earth,sun-earth)
    width = earth*(length-m)/length
    alternate = earth-Fraction((sun-earth)*m,s)
    if width != alternate:
        raise ArithmeticError('Cone and diameter formulas disagree')
    carried = Fraction(earth*(143620-m),143620)
    scale = Fraction(c.R,m)
    event('cone', source='IV.39–40, Mahābhāskarīya V.72–73', unit='yojana',
          inputs=[earth,sun,moon,s,m], length=str(length), width=str(width),
          independent=str(alternate), carried=str(carried), printed=689,
          residual=float(carried-689))
    check = []
    for label,value,reading,expected in [
        ('Shadow diameter',width*scale,'80 (II.18)',80),
        ('Shadow radius',width*scale/2,'800 | 19',800+Fraction(19,60)),
        ('Radius using 689',689*scale/2,'800 | 19',800+Fraction(19,60)),
        ('Moon',moon*scale,'31 | 10',31+Fraction(10,60)),
        ('Sun at 459,585',Fraction(sun*c.R,s),'33 | 00',33),
        ('Sun at 457,585',Fraction(sun*c.R,457585),'33 | 00',33),
    ]:
        row = dict(label=label, arcmin=float(value), reading=reading, delta_arcmin=float(value-expected))
        event('angle', source='Someśvara IV.40 and Bhāskara I II.18', R=c.R,
              exact_arcmin=str(value), expected_if_sexagesimal=float(expected),**row)
        check.append(row)
    return dict(angles=check, independent_width=float(alternate), carried_width=float(carried))
