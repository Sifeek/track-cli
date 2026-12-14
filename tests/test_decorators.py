import unittest
from trackscli.decorators import count_calls, log_calls


class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def f(x):
            return x

        f(1)
        f(2)
        self.assertEqual(f.call_count, 2)

    def test_log_calls_preserves_name(self):
        @log_calls
        def add(a, b):
            return a * b

        self.assertEqual(add(2, 3), 6)
        self.assertEqual(add.__name__, "add")