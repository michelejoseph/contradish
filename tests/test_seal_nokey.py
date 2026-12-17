import os, shutil, pytest
from contradish import seal as S


def test_append_without_operator_key_writes_nothing(tmp_path):
    d = str(tmp_path / "s")
    sl = S.Seal.create(d, authorities=["00" * 32]) if hasattr(S.Seal, "create") else None
    if sl is None:
        pytest.skip("no Seal.create")
    before = open(os.path.join(d, "entries.jsonl")).read()
    os.remove(os.path.join(d, "operator.key"))
    with pytest.raises(S.SealError):
        S.Seal(d)._append("evidence", {"x": 1}, label="t")
    assert open(os.path.join(d, "entries.jsonl")).read() == before
    assert os.listdir(os.path.join(d, "objects")) == []
