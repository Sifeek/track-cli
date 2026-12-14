import unittest
from trackscli.factories import (
    create_genre_filter,
    create_duration_filter,
    create_bpm_filter,
    create_pipeline,
)

TRACKS = [
    {"title": "Rock1", "genre": "rock", "duration": 200, "bpm": 120},
    {"title": "Jazz1", "genre": "jazz", "duration": 300, "bpm": 90},
    {"title": "Rock2", "genre": "rock", "duration": 150, "bpm": 140},
]


class TestFactories(unittest.TestCase):
    def test_genre_filter(self):
        f = create_genre_filter("rock")
        result = [t["title"] for t in TRACKS if f(t)]
        self.assertEqual(result, ["Rock1", "Rock2"])

    def test_duration_filter(self):
        f = create_duration_filter(180)
        result = [t["title"] for t in TRACKS if f(t)]
        self.assertEqual(result, ["Rock2"])

    def test_bpm_filter(self):
        f = create_bpm_filter(100, 220)
        result = [t["title"] for t in TRACKS if f(t)]
        self.assertEqual(result, ["Rock1", "Rock2"])

    def test_pipeline_empty(self):
        pipe = create_pipeline([])
        self.assertEqual(pipe(TRACKS), TRACKS)