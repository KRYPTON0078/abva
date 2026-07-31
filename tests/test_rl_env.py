"""RL env and curriculum smoke tests."""

from abva.rl.curriculum import reward_for_transcript, stages_for
from abva.rl.env import ACTION_VOCAB, BinaryIOEnv, build_vocab


def test_action_vocab_nonempty():
    assert len(ACTION_VOCAB) >= 8


def test_env_spaces():
    env = BinaryIOEnv("challenges/C2_menu_overflow/vuln")
    assert env.action_space.n == len(env.vocab)
    assert env.observation_space.shape == (5,)


def test_curriculum_c9():
    stages = stages_for("challenges/C9_multistage_menu/vuln")
    assert len(stages) >= 2
    reward = reward_for_transcript(
        "challenges/C9_multistage_menu/vuln", b"STAGE1 STAGE2 VULN"
    )
    assert reward > 0


def test_build_vocab_includes_extras():
    vocab = build_vocab("challenges/C5_guarded_path/vuln")
    assert any("OPEN" in v for v in vocab)
