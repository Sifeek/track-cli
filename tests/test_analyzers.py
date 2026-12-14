import unittest
from trackscli.analyzers import MusicAnalyzer
from trackscli.factories import create_genre_filter

TRACKS = [
    {"title": "Rock1", "genre": "rock", "duration": 200, "bpm": 120},
    {"title": "Jazz1", "genre": "jazz", "duration": 300, "bpm": 90},
    {"title": "Rock2", "genre": "rock", "duration": 150, "bpm": 140},
]


class TestAnalyzer(unittest.TestCase):
    def test_len(self):
        a = MusicAnalyzer(TRACKS)
        self.assertEqual(len(a), 3)

    def test_history(self):
        a = MusicAnalyzer(TRACKS)
        a(create_genre_filter("rock"))
        self.assertEqual(len(a), 2)
        self.assertEqual(a.history(), ["genre_filter(rock)"])