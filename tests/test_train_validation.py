import pytest

from src.train import construire_pipeline


@pytest.mark.parametrize("ngram_max", [0, -1])
def test_ngram_max_must_be_at_least_one(ngram_max):
    with pytest.raises(ValueError, match="ngram_max"):
        construire_pipeline(ngram_max, 2, 42)
