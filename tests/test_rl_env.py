"""RL env and curriculum smoke tests."""

from abva.rl.curriculum import reward_for_transcript, stages_for
from abva.rl.env import ACTION_VOCAB, BinaryIOEnv, build_vocab


def test_action_vocab_nonempty():
