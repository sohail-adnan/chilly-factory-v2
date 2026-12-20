def test_pipeline_stages():
    stages=["contract","build","ci","review","staging"]
    assert len(stages)==5
