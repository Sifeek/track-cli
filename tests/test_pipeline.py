import unittest
from trackscli.pipeline import TrackPipeline
from trackscli.factories import create_genre_filter, create_duration_filter

TRACKS = [
    {"title": "Rock1", "genre": "rock", "duration": 200, "bpm": 120},
    {"title": "Jazz1", "genre": "jazz", "duration": 300, "bpm": 90},
    {"title": "Rock2", "genre": "rock", "duration": 150, "bpm": 140},
]


class TestPipeline(unittest.TestCase):
    def test_process(self):
        pipe = TrackPipeline([create_genre_filter("rock")])
        result = pipe.process(TRACKS)
        self.assertEqual([t["title"] for t in result], ["Rock1", "Rock2"])

    def test_len(self):
        pipe = TrackPipeline([create_genre_filter("rock"), create_duration_filter(160) ])
        self.assertEqual(len(pipe), 2)