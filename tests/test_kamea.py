import json
import unittest

from agentbga.game import GameRuleError
from agentbga.registry import get_game


class KameaTests(unittest.TestCase):
    def setUp(self):
        self.game = get_game("kamea")
        self.start = self.game.setup(2, 42)

    def replay(self, moves):
        state = self.start
        for move in moves.split():
            seat = state["active_seat"]
            action = {"type": "move", "move": move}
            state, events = self.game.apply_action(state, seat, action)
            self.assertEqual("action_accepted", events[0]["type"])
            state = json.loads(json.dumps(state))
            self.game.validate_state(state)
        return state

    def test_opening(self):
        original = self.game.state_hash(self.start)
        self.assertEqual(24, len(self.game.legal_actions(self.start, 0)))
        self.assertFalse(self.game.legal_actions(self.start, 1))
        for seat, move in [(0, "a1-a7"), (1, "a7-d4")]:
            with self.assertRaises(GameRuleError):
                self.game.apply_action(self.start, seat, {"type": "move", "move": move})
        after = self.replay("a1-d4 a7-d4")
        self.assertIn("Bp", self.game.observe(after, 1)["board"])
        self.assertEqual(original, self.game.state_hash(self.start))

    def test_terminal_positions(self):
        for line, reason, winner in [
            ("f1-f3 e7-e4 b1-e4 g7-e5 e4-b7 a7-d4 g1-d4 e5-e2 d4-d7", "territory", 0),
            ("c1-c4 f7-c4 g1-e3 c4-f1 e1-d3 f1-d1 d3-e2 d1-e3 a1-d4 g7-d4 e2-e3 d4-e3", "capture", 1),
            ("f1-f4 b7-b4 f4-f1 b4-b7 " * 2, "repetition", None),
        ]:
            with self.subTest(reason=reason):
                final = self.replay(line)
                self.assertEqual("finished", final["status"])
                self.assertEqual(reason, final["position"]["reason"])
                self.assertEqual([], self.game.decision_seats(final))
                ranks = self.game.rankings(final)
                if winner is None:
                    self.assertEqual([1, 1], [row["rank"] for row in ranks])
                else:
                    self.assertEqual(winner, ranks[0]["seat"])
                    self.assertEqual(2, ranks[1]["rank"])
