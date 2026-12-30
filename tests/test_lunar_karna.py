import json
import math
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from canon import R
from intersection_audit import RE, RM, RS
from kali_state_audit import ROOT
from lunar_karna_audit import native, compare, frozen
from tithi_clock_audit import fingerprint

class LunarKarnaTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'validation/lunar_karna.json').read_text())

    def test_ledger_and_reference(self):
        d=self.d
        keys=('sources','rows','first_profiles','latitude_profiles','frozen_sha256',
              'constants_changed','baseline_changed','reference_before_prediction')
        p={k:d[k] for k in keys}
        self.assertEqual(fingerprint(p),d['predictions_sha256'])
        self.assertEqual(frozen(),p['frozen_sha256'])
        self.assertEqual(compare(p,lambda *a,**kw:None),{k:d[k] for k in ('summary','cases','comparisons')})
        self.assertEqual(len(d['rows']),74)
        self.assertEqual(len(d['cases']),4)
        self.assertEqual(d['summary']['matches'],70)
        self.assertEqual(d['summary']['second_only_blocked'],3)
        self.assertEqual(d['summary']['broad_blocked'],3)
        self.assertEqual(d['summary']['signed_source_blocked'],4)
        self.assertEqual(len(d['summary']['variants']),18)
        self.assertFalse(d['constants_changed'])
        self.assertFalse(d['baseline_changed'])
        self.assertLess(d['summary']['iterations']['secant']['max_duration_delta_min'],1e-5)
        self.assertEqual(d['summary']['iterations']['contact_daily']['converged'],17)

    def test_blind_native_reproduction(self):
        wanted={self.d['rows'][0]['k'],*(r['k'] for r in self.d['cases'])}
        read=Path.read_text
        def gate(path,*a,**kw):
            if 'validation' in path.parts or 'evidence' in path.parts:
                raise AssertionError('Premature reference read')
            return read(path,*a,**kw)
        with patch.object(Path,'read_text',gate):
            p=native(lambda *a,**kw:None,only=wanted)
        self.assertEqual(p['rows'],[r for r in self.d['rows'] if r['k'] in wanted])

    def test_envelope_covers_interior_and_endpoint_samples(self):
        # Independent analytic signed cone at extrema and interior points
        # of all three distance/latitude envelopes for every phase.
        mix=lambda a,b,i:a+(b-a)*i/4
        for row in self.d['rows']:
            for z in row['bounds'].values():
                for i in range(5):
                    M1=mix(*z['first_moon'],i);S1=mix(*z['first_sun'],i)
                    for j in range(5):
                        b=math.radians(mix(*z['first_latitude_deg'],j))
                        e=z['longitude_bound_rad']*(j-2)/2
                        for u in (-1,0,1):
                            if z['source_amplitude']:
                                M=math.hypot(M1+z['radial_yojana'],z['transverse_yojana'])
                                S=S1+z['amplitude_yojana']
                            else:
                                M=M1+u*R/2;S=S1-u*R/2
                            beta=b*M1/M
                            h=M*math.hypot(math.sin(beta),math.cos(beta)*math.sin(e))
                            x=M*math.cos(beta)*math.cos(e)
                            for edge,scale,sign,constant in (
                                ('penumbra',RS+RE,-1,-RE-RM),
                                ('outer',RS-RE,1,-RE-RM),
                                ('inner',RS-RE,1,-RE+RM)):
                                q=scale/S;g=h*math.sqrt(1-q*q)+sign*q*x+constant
                                lim=z['edges'][edge]
                                self.assertGreaterEqual(g,lim['lower']-1e-8)
                                self.assertLessEqual(g,lim['upper']+1e-8)
