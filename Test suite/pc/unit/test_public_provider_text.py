"""Provider-text normalization checks without network or publication."""
import unittest

from stemwise_engine.source_recording_content import _covers_published_lines
from stemwise_engine.lyrics_acquire import LyricsAcquisitionError, _normalize_text


class ProviderTextTests(unittest.TestCase):
    def test_crlf_trailing_spaces_and_tabs_do_not_create_invalid_draft(self):
        self.assertEqual(
            _normalize_text("\r\nFirst  line  \r\n\t\r\nSecond line\t\r\n"),
            "First  line\n\nSecond line",
        )

    def test_blank_provider_reply_is_not_admitted(self):
        with self.assertRaises(LyricsAcquisitionError):
            _normalize_text(" \t\r\n")

    def test_arabic_contextual_glyphs_cover_identical_lyrics(self):
        original = {'language': 'ar', 'text': 'أنتِ هنا\nسلام'}
        source = 'ﺃﻧﺖِ ﻫﻨﺎ\nﺳﻼﻡ'
        self.assertTrue(_covers_published_lines(original, source))
        self.assertFalse(_covers_published_lines(original, source.replace('ﺖِ', 'ﺖُ')))
        self.assertFalse(_covers_published_lines(original, source.replace('ﺳﻼﻡ', 'ﻛﻼﻡ')))
        self.assertFalse(_covers_published_lines(original, source.replace('ﺖِ ﻫ', 'ﺖِﻫ')))
        self.assertEqual(original['text'], 'أنتِ هنا\nسلام')

    def test_mixed_language_arabic_and_phrase_abbreviation(self):
        mixed = {'language': 'mul', 'componentLanguages': ['ar', 'en'], 'text': 'Hello\nسلام'}
        self.assertTrue(_covers_published_lines(mixed, 'Hello\nﺳﻼﻡ'))
        expanded = {'language': 'ar', 'text': 'صلى الله عليه وسلم'}
        self.assertFalse(_covers_published_lines(expanded, 'ﷺ'))
