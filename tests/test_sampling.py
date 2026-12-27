"""CPU-only checks for rank-window probabilities and autoregressive cue sampling."""

from importlib.util import find_spec
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "clinamen" / "scripts"))
from clinamen_runtime.sampling import SamplingPolicy, distribution, ordinal

HAS_TORCH = find_spec("torch") is not None
if HAS_TORCH:
    import torch
    from clinamen_runtime.open_vocab import MAX_ROUNDS, MAX_TOKENS, VocabularySampler, propose, text_ids


class PolicyTests(unittest.TestCase):
    def test_invalid_options(self):
        for key, values in {
            "rank_min": [0, -1, 1.5, True, None],
            "rank_max": [0, -1, 2.5, False],
            "temperature": [0, -1, float("inf"), float("nan"), True],
            "randomness": [-0.01, 1.01, float("nan"), False],
            "top_p": [0, -1, 1.01, float("nan"), True],
            "sampling": ["greedy", None],
            "sampling_scope": ["invalid", None],
        }.items():
            for value in values:
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    SamplingPolicy(**{key: value})
        with self.assertRaises(ValueError):
            SamplingPolicy(rank_min=6, rank_max=5)

    def test_window_must_fit(self):
        self.assertEqual(SamplingPolicy(rank_min=5, rank_max=20).bounds(20), (4, 20))
        self.assertEqual(SamplingPolicy(rank_min=5).bounds(7), (4, 7))
        for policy in (SamplingPolicy(rank_min=21), SamplingPolicy(rank_max=21)):
            with self.assertRaises(ValueError):
                policy.bounds(20)


@unittest.skipUnless(HAS_TORCH, "PyTorch required for CPU probability checks")
class DistributionTests(unittest.TestCase):
    def check_mass(self, scores, expected_ids, expected_mass, **options):
        indices, mass = distribution(scores, SamplingPolicy(**options))
        self.assertEqual(indices.tolist(), list(expected_ids))
        self.assertAlmostEqual(mass.sum().item(), 1.0, places=12)
        torch.testing.assert_close(
            mass, torch.tensor(expected_mass, dtype=torch.float64), rtol=1e-12, atol=1e-14
        )

    def test_temperature_mixture_and_uniform_override(self):
        scores = torch.tensor([1.0, 4.0, 9.0], dtype=torch.float64).log()
        for temp, weights in ((0.5, [1, 16, 81]), (1, [1, 4, 9]), (2, [1, 2, 3])):
            for r in (0.0, 0.1, 0.375, 0.75, 0.999, 1.0):
                with self.subTest(temperature=temp, randomness=r):
                    expected = [(1 - r) * w / sum(weights) + r / 3 for w in weights]
                    self.check_mass(scores, range(3), expected, temperature=temp, randomness=r)
            self.check_mass(
                scores, range(3), [1 / 3] * 3, temperature=temp, sampling="uniform", randomness=0.1
            )

    def test_inclusive_ranks_and_singleton(self):
        scores = torch.arange(24, dtype=torch.float64)
        self.check_mass(
            scores, range(19, 3, -1), [1 / 16] * 16, rank_min=5, rank_max=20, sampling="uniform"
        )
        self.check_mass(scores, [4], [1.0], rank_min=20, rank_max=20, top_p=0.01)
        self.check_mass(scores, [0], [1.0], rank_min=24)

    def test_stable_tie_break_and_ordinal(self):
        scores = torch.tensor([8.0, 1.0, 8.0, 1.0, 8.0, 5.0])
        self.assertEqual([ordinal(scores, i) for i in range(6)], [1, 5, 2, 6, 3, 4])
        self.check_mass(scores, [2, 4, 5, 1], [0.25] * 4, rank_min=2, rank_max=5, randomness=1.0)

    def test_pure_top_p_has_no_top_k_cap_and_includes_exact_boundary(self):
        scores = torch.zeros(2048)
        self.check_mass(scores, range(1536), [1 / 1536] * 1536, top_p=0.75)
        self.check_mass(scores, [0], [1.0], top_p=0.0001)

    def test_temperature_then_window_nucleus_then_mixture(self):
        # Ranks 2..6 at T=2 weigh 5:4:3:2:1. The third passes .7 (9/15 < .7 < 12/15).
        # At T=1 only two survive. Mixing .6 before truncation would retain four.
        scores = torch.tensor([4, 9, 10000, 1, 25, 16] + [0.25] * 20, dtype=torch.float64).log()
        options = dict(rank_min=2, rank_max=6, top_p=0.7)
        self.check_mass(scores, [4, 5], [25 / 41, 16 / 41], **options)
        self.check_mass(scores, [4, 5, 1], [5 / 12, 4 / 12, 3 / 12], temperature=2, **options)
        self.check_mass(
            scores, [4, 5, 1], [11 / 30, 10 / 30, 9 / 30], temperature=2, randomness=0.6, **options
        )
        self.check_mass(scores, [4, 5, 1], [1 / 3] * 3, temperature=2, sampling="uniform", **options)

    def test_empty_nonfinite_or_nonvector_logits(self):
        for scores in ([], [0, float("nan")], [float("inf")], [-float("inf")], [[0, 1]], 1):
            with self.subTest(scores=scores), self.assertRaises(ValueError):
                distribution(torch.tensor(scores), SamplingPolicy())


class TinyTokenizer:
    """Sparse IDs, with separate registered and added control tokens."""

    eos_token_id = 0
    pad_token_id = 1
    all_special_ids = [2]
    added_tokens_decoder = {4: SimpleNamespace(special=True), 5: SimpleNamespace(special=False)}

    def __init__(self, pieces):
        self.pieces = {5 + 2 * i: value for i, value in enumerate(pieces)}
        self.width = max(self.pieces) + 3

    def get_vocab(self):
        return {str(i): i for i in (0, 1, 2, 4, *reversed(self.pieces))}

    def encode(self, text, **kwargs):
        return torch.tensor([[2]], device="cpu")

    def decode(self, ids):
        return "".join(self.pieces[i] for i in ids)


class TinyModel:
    """Script a winning token per row and step. All other logits are finite."""

    def __init__(self, tok, steps):
        self.lm_head = SimpleNamespace(weight=torch.empty((tok.width, 1), device="cpu"))
        self.steps = iter(steps)
        self.calls = []

    def __call__(self, *, input_ids, past_key_values, logits_to_keep, use_cache):
        self.calls.append(input_ids.tolist())
        batch = len(input_ids)
        logits = torch.full((batch, 1, len(self.lm_head.weight)), -1000.0, device="cpu")
        winners = next(self.steps)
        if len(winners) != batch:
            raise AssertionError("Unexpected batch size")
        logits[range(batch), 0, winners] = 1000.0
        return SimpleNamespace(logits=logits, past_key_values=(past_key_values or 0) + 1)


@unittest.skipUnless(HAS_TORCH, "PyTorch required for CPU cue checks")
class VocabularyTests(unittest.TestCase):
    def test_sparse_ids_exclude_padding_control_and_unused_projection_rows(self):
        tok = TinyTokenizer("甲乙丙")
        self.assertEqual(text_ids(tok, tok.width), ([5, 7, 9], 7))
        sampler = VocabularySampler(tok, tok.width, "cpu", SamplingPolicy(rank_max=1), seed=2)
        self.assertEqual(sampler.start_ids.tolist(), [5, 7, 9])
        self.assertEqual(sampler.ids.tolist(), [0, 5, 7, 9])
        scores = torch.full((tok.width,), 999.0)
        scores[[5, 7, 9]] = torch.tensor([0.0, 2.0, 1.0])
        self.assertEqual(sampler.choose(scores, first=True)["id"], 7)
        self.assertEqual(sampler.choose(scores, first=False)["id"], 0)
        with self.assertRaises(ValueError):
            text_ids(tok, 9)
        with self.assertRaises(ValueError):
            VocabularySampler(tok, tok.width, "cpu", SamplingPolicy(rank_max=4), seed=2)
        tok.all_special_ids = [2, 5, 7, 9]
        with self.assertRaises(ValueError):
            text_ids(tok, tok.width)
        tok.eos_token_id = None
        with self.assertRaisesRegex(ValueError, "EOS"):
            VocabularySampler(tok, tok.width, "cpu", SamplingPolicy(), seed=2)

    def test_rank_window_endpoints_ties_and_local_seed_replay(self):
        tok = TinyTokenizer("abcdefghijklmnopqrstuvwx")
        scores = torch.zeros(tok.width)
        policy = SamplingPolicy(rank_min=5, rank_max=20, sampling="uniform")

        def draws(seed):
            sampler = VocabularySampler(tok, tok.width, "cpu", policy, seed)
            return [sampler.choose(scores, first=True) for _ in range(256)]

        rng = torch.get_rng_state()
        records = draws(97)
        self.assertTrue(torch.equal(rng, torch.get_rng_state()))
        self.assertNotEqual(records, draws(98))
        self.assertEqual(records, draws(97))
        self.assertEqual({r["rank"] for r in records}, set(range(5, 21)))
        for record in records:
            rank = record["rank"]
            self.assertEqual(
                record,
                dict(id=5 + 2 * (rank - 1), rank=rank, support=16, probability=1 / 16, non_top1=True),
            )

    def test_policy_scope_for_first_and_later_tokens(self):
        tok = TinyTokenizer("甲乙丙")
        for scope, expected in (
            ("cue", (1, 1)),
            ("all", (1, 1)),
            ("cue_start", (1, 4)),
            ("output", (3, 4)),
        ):
            with self.subTest(scope=scope):
                policy = SamplingPolicy(rank_max=1, sampling_scope=scope)
                model = TinyModel(tok, [[7], [0]])
                words, info, attempts = propose(model, tok, 1, 3, policy)
                self.assertEqual(words, ["乙"])
                self.assertEqual(
                    info["method"], "full-vocabulary" if scope == "output" else "rank-window"
                )
                steps = attempts[0]["steps"]
                self.assertEqual(tuple(step["support"] for step in steps), expected)

    def test_weighted_seed_replay_with_top_p_and_sparse_ids(self):
        tok = TinyTokenizer("甲乙丙丁戊己")
        policy = SamplingPolicy(rank_min=2, rank_max=6, top_p=0.7, temperature=2, randomness=0.6)
        logits = torch.full((tok.width,), 9999.0)
        logits[list(tok.pieces)] = torch.tensor([4.0, 9.0, 10000.0, 1.0, 25.0, 16.0]).log()

        def draws(seed):
            sampler = VocabularySampler(tok, tok.width, "cpu", policy, seed)
            return [sampler.choose(logits, first=True) for _ in range(64)]

        records = draws(11)
        self.assertEqual(records, draws(11))
        self.assertNotEqual(records, draws(12))
        outcomes = {13: (2, 11 / 30), 15: (3, 10 / 30), 7: (4, 9 / 30)}
        self.assertEqual({r["id"] for r in records}, set(outcomes))
        for step in records:
            rank, probability = outcomes[step["id"]]
            self.assertEqual((step["rank"], step["support"]), (rank, 3))
            self.assertAlmostEqual(step["probability"], probability, places=7)

    def test_top_p_method_and_replayed_trace(self):
        tok = TinyTokenizer("abcdefghijklmnop")
        for first, method, support in [(1, "top-p", 12), (5, "rank-window+top-p", 9)]:
            with self.subTest(first=first):
                policy = SamplingPolicy(rank_min=first, top_p=0.75, sampling_scope="cue_start")
                # A control token wins the raw logits. The remaining text IDs are tied.
                result = propose(TinyModel(tok, [[2], [0]]), tok, 1, 7, policy)
                self.assertEqual(result, propose(TinyModel(tok, [[2], [0]]), tok, 1, 7, policy))
                words, info, attempts = result
                self.assertEqual(info["method"], method)
                self.assertEqual(info["first_support"], [support])
                rank = info["first_ranks"][0]
                self.assertIn(rank, range(first, first + support))
                self.assertEqual(words, [tok.pieces[5 + 2 * (rank - 1)]])
                self.assertAlmostEqual(attempts[0]["steps"][0]["probability"], 1 / support)

    def test_completed_rows_retries_and_trace(self):
        tok = TinyTokenizer(["沙漏，余字", "回", "廊", "沙漏", "雪", "帆", "舟"])
        model = TinyModel(tok, [[5, 7, 11, 13], [0, 9, 0, 0], [0, 0, 0, 0], [15, 17], [0, 0]])
        words, info, attempts = propose(model, tok, 4, 97, SamplingPolicy(rank_max=1), avoid=["雪"])
        self.assertEqual(words, ["沙漏", "回廊", "帆", "舟"])
        self.assertEqual(model.calls[2], [[0], [9], [0], [0]])
        self.assertEqual([a["round"] for a in attempts], [1, 1, 1, 1, 2, 2])
        self.assertEqual(
            [a["rejected"] for a in attempts],
            [None, None, "duplicate", "topic_or_exclusion", None, None],
        )
        self.assertEqual([len(a["steps"]) for a in attempts], [1, 3, 2, 2, 2, 2])
        self.assertEqual((info["tokens"], info["non_top1"]), (12, 0))
        self.assertEqual((info["requested"], info["accepted"], info["rejections"]), (4, 4, 2))
        self.assertEqual(info["first_ranks"], [1] * 4)
        self.assertEqual(info["first_support"], [1] * 4)

    def test_invalid_or_unfinished_cues_never_widen_the_window(self):
        policy = SamplingPolicy(rank_max=1)
        for piece, topic, avoid in [("123", "", []), ("甲", "甲方", []), ("Ｆｉｓｈ", "", ["fish"])]:
            with self.subTest(piece=piece):
                tok = TinyTokenizer([piece, "可用"])
                model = TinyModel(tok, [[5], [0]] * MAX_ROUNDS)
                with self.assertRaisesRegex(RuntimeError, "no usable cue"):
                    propose(model, tok, 1, 1, policy, topic=topic, avoid=avoid)
                self.assertEqual(len(model.calls), 2 * MAX_ROUNDS)
        tok = TinyTokenizer(["甲"])
        unfinished = TinyModel(tok, [[5]] * (MAX_TOKENS * MAX_ROUNDS))
        with self.assertRaisesRegex(RuntimeError, "no usable cue"):
            propose(unfinished, tok, 1, 1, policy)
        self.assertEqual(len(unfinished.calls), MAX_TOKENS * MAX_ROUNDS)


if __name__ == "__main__":
    unittest.main()
