"""Model-free regression for independent release and following-onset review."""
import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from stemwise_engine.delivery_timing import checked_listening_review, review_binding
from stemwise_engine.word_timing_review import inspect
from stemwise_engine.workflow_records import FutureSongError


def observed(text, identity, start, end):
    return {'text': text, 'wordId': identity, 'startMs': start, 'endMs': end,
            'vocalCropRangeMs': [[start, start], [end, end]], 'vocalContrast': [True, True],
            'massWithin100ms': {'mix': [.9, .8], 'lead': [.9, .9], 'backing': [.05, .05]}}


def example():
    original = {'text': 'One\nFrom', 'language': 'en'}
    track = {'format': 'regional', 'lines': [
        {'text': text, 'words': [
            {'startUtf16': 0, 'endUtf16': len(text), 'timing': {
                'status': 'estimated', 'startMs': start, 'endMs': end}}]}
        for text, start, end in [('One', 500, 700), ('From', 700, 1300)]]}
    def native(end, identity='first'):
        return {'startMs': 500, 'endMs': end,
                'words': [{'occurrenceWordId': identity, 'startMs': 500, 'endMs': end}]}
    summary = {'wordLineCount': 0, 'occurrenceCandidates': [
        {'sourcePhysicalIndex': 0, 'publishDecision': {'result': 'unresolved'},
         'familyCandidates': {'a': native(700), 'b': native(2200)}},
        {'sourcePhysicalIndex': 1, 'publishDecision': {'result': 'unresolved'}, 'familyCandidates': {}}]}
    guide = [{'words': [observed('One', 'first', 500, 2200)]},
             {'words': [observed('From', 'second', 4200, 4600)]}]
    return original, track, summary, guide


class PairedTimingTest(unittest.TestCase):
    def test_shared_clip_reaches_later_onset_without_changing_selected_timing(self):
        original, track, summary, guide = example()
        before = copy.deepcopy(track)
        plain, = inspect(original, track, summary, {}, 6000, None)['publicationFlags']
        self.assertEqual(plain['clip']['endMs'], 3400)
        release, onset = inspect(original, track, summary, {}, 6000, None, single=guide)['publicationFlags']
        self.assertEqual(release['followingPlacement']['vocalStartRangeMs'], [4200, 4200])
        self.assertEqual(release['clip'], {'startMs': 0, 'endMs': 5400})
        self.assertEqual(onset['clip'], release['clip'])
        self.assertEqual((onset['line'], onset['wordIndex'], onset['word'], onset['reason']),
                         (2, 1, 'From', 'differs-from-retained-word-start'))
        self.assertEqual(track, before)

    def test_wav_excerpt_contains_the_late_attack(self):
        import base64
        import io

        import numpy as np
        import soundfile as sf

        from stemwise_engine.common import sha256_file
        from stemwise_engine.listening_comparison import _excerpt

        original, track, summary, guide = example()
        release = inspect(original, track, summary, {}, 6000, None, single=guide)['publicationFlags'][0]
        clip = release['clip']
        rate = 8000
        pcm = np.zeros(6 * rate)
        pcm[42 * rate // 10:43 * rate // 10] = .25
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'generated.wav'
            sf.write(path, pcm, rate, subtype='PCM_16')
            encoded = _excerpt(path, sha256_file(path), 6000, clip['startMs'], clip['endMs'])
            samples, read_rate = sf.read(io.BytesIO(base64.b64decode(encoded)))
        self.assertEqual(read_rate, rate)
        self.assertEqual(len(samples), 54 * rate // 10)
        self.assertAlmostEqual(samples[42 * rate // 10], .25)

    def test_release_review_alone_leaves_following_onset_open(self):
        original, track, summary, guide = example()
        flags = inspect(original, track, summary, {}, 6000, None, single=guide)['publicationFlags']
        job = {'videoId': 'abcdefghijk'}
        binding = review_binding(job['videoId'], 'a' * 64, track, flags)
        def decision(flag, heard):
            return {**{key: flag[key] for key in ('line', 'wordIndex', 'startMs', 'endMs', 'reason')},
                    'disposition': 'confirmed-on-recording', 'heard': heard}
        with TemporaryDirectory() as directory:
            root = Path(directory)
            flow = SimpleNamespace(_job_dir=lambda _: root)
            path = root / 'delivery-timing-review.json'
            review = {'binding': binding, 'reviewer': 'Fixture reviewer',
                      'decisions': [decision(flags[0], 'Compared the release.')]}
            path.write_text(json.dumps(review), encoding='utf-8')
            with self.assertRaisesRegex(FutureSongError, 'individual disposition'):
                checked_listening_review(flow, job, binding, flags)
        # Independent acoustic evidence for the preceding release does not clear the onset either.
        onset, = inspect(original, track, summary, {}, 6000, None, single=guide,
                         resolved_releases={(0, 0): (500, 700, 'e' * 64)})['publicationFlags']
        self.assertEqual(onset['reason'], 'differs-from-retained-word-start')

    def test_wrong_guide_word_weak_attack_and_wrong_occurrence_abstain(self):
        for change in ('word', 'attack', 'occurrence'):
            with self.subTest(change=change):
                original, track, summary, guide = example()
                if change == 'word':
                    guide[1]['words'][0]['text'] = 'Form'
                elif change == 'attack':
                    guide[1]['words'][0]['vocalContrast'][0] = False
                else:
                    summary['occurrenceCandidates'][0]['familyCandidates']['b']['words'][0][
                        'occurrenceWordId'] = 'other'
                flags = inspect(original, track, summary, {}, 6000, None, single=guide)['publicationFlags']
                self.assertFalse(any(f['line'] == 2 or 'followingPlacement' in f for f in flags))
