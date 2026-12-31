"""The one-file reader's gzip payload is a serialization change only."""
import json
from pathlib import Path
from unittest import TestCase
from reader.refresh_commentaries import pack_audit, unpack_audit

ROOT=Path(__file__).resolve().parents[1]

class ReaderPayloadTest(TestCase):
    def test_single_file_keeps_all_validation(self):
        page=(ROOT/'index.html').read_text()
        reviewed={p.stem:json.loads(p.read_text()) for p in (ROOT/'validation').glob('*.json')}
        embedded=unpack_audit(page)
        self.assertEqual(embedded.keys(),reviewed.keys())
        # Reader intentionally omits large raw per-phase ledgers; all other
        # fields must be preserved, and the full ledgers remain in the repo.
        compact={'parameter_attribution_audit','phase_attribution_audit',
                 'clock_frame_mandocca_audit','observed_clock_apsis_audit'}
        for key,full in reviewed.items():
            expected={k:v for k,v in full.items() if not (key in compact and k in ('rows','sites'))}
            self.assertEqual(embedded[key],expected, key)
        self.assertIn('DecompressionStream',page)
        self.assertIn('id="atlasRuntime"',page)
        self.assertIn('commentary-lunarprojection',page)
        self.assertIn('commentary-meanclock',page)

    def test_roundtrip_and_legacy(self):
        d={'test':{'value':3.14,'Sanskrit':'पात'}}
        self.assertEqual(unpack_audit('<script id="packedAudit" type="application/octet-stream">'+pack_audit(d)+'</script>'),d)
        self.assertEqual(unpack_audit('<script>const canon={},audit='+json.dumps(d)+';</script>'),d)
