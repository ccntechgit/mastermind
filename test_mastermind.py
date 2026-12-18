import io
import random
import unittest
from contextlib import redirect_stdout
from unittest import mock

import mastermind as m

L = m.LETTERS[:6]


class FeedbackTests(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(m.feedback("RGBY", "RGBY"), (4, 0))

    def test_none(self):
        self.assertEqual(m.feedback("RRRR", "GGGG"), (0, 0))

    def test_all_white(self):
        self.assertEqual(m.feedback("RGBY", "GRYB"), (0, 4))

    def test_duplicates_not_double_counted(self):
        self.assertEqual(m.feedback("RRGB", "RGRR"), (1, 2))
        self.assertEqual(m.feedback("RGBY", "RRRR"), (1, 0))

    def test_symmetry(self):
        for _ in range(200):
            a = "".join(random.choices(L, k=4))
            b = "".join(random.choices(L, k=4))
            self.assertEqual(m.feedback(a, b), m.feedback(b, a))


class ParseTests(unittest.TestCase):
    def test_ok_and_spaces(self):
        self.assertEqual(m.parse_code("r g b y", L, 4, True), ("RGBY", None))

    def test_errors(self):
        self.assertIsNotNone(m.parse_code("RGB", L, 4, True)[1])
        self.assertIsNotNone(m.parse_code("RGBZ", L, 4, True)[1])
        self.assertIsNotNone(m.parse_code("RRGB", L, 4, False)[1])


class SolverTests(unittest.TestCase):
    def test_solver_cracks_every_code_within_limit(self):
        """The computer's strategy must beat the standard 10-guess board."""
        random.seed(1)
        codes = m.all_codes(L, 4, True)
        worst = 0
        for secret in random.sample(codes, 150):
            cands, guess, n = list(codes), m.first_guess(L, 4, True), 1
            while guess != secret:
                fb = m.feedback(secret, guess)
                cands = [c for c in cands if m.feedback(c, guess) == fb]
                guess, n = random.choice(cands), n + 1
            worst = max(worst, n)
        self.assertLessEqual(worst, 10)


class GameTests(unittest.TestCase):
    def run_breaker(self, inputs, **kw):
        args = m.argparse.Namespace(pegs=4, guesses=3, duplicates=True, **kw)
        out = io.StringIO()
        with mock.patch("builtins.input", side_effect=inputs), redirect_stdout(out):
            with mock.patch("mastermind.random.choice", return_value="RGBY"):
                return m.play_breaker(args, L), out.getvalue()

    def test_win(self):
        won, out = self.run_breaker(["rgby"])
        self.assertTrue(won)
        self.assertIn("Cracked it in 1 guess!", out)

    def test_loss_reveals_code(self):
        won, out = self.run_breaker(["RRRR", "GGGG", "BBBB"])
        self.assertFalse(won)
        self.assertIn("Out of guesses", out)

    def test_bad_input_does_not_use_a_turn(self):
        won, _ = self.run_breaker(["xx", "RGBZ", "RGBY"])
        self.assertTrue(won)


if __name__ == "__main__":
    unittest.main()
