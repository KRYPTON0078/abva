"""RL env and curriculum smoke tests."""

from abva.rl.curriculum import reward_for_transcript, stages_for
from abva.rl.env import ACTION_VOCAB, BinaryIOEnv, build_vocab


def test_action_vocab_nonempty():
    assert len(ACTION_VOCAB) >= 8


def test_env_spaces():
    env = BinaryIOEnv("challenges/C2_menu_overflow/vuln")
    assert env.action_space.n == len(env.vocab)
    assert env.observation_space.shape == (5,)
