from app.config import Settings


def test_default_model_is_pinned():
    # An alias like "-latest" can change without notice and breaks comparability.
    assert not Settings(_env_file=None).mistral_model.endswith("-latest")