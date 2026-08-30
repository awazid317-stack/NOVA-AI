from memory import MemoryStore


def test_memory_is_persistent_and_deduplicated(tmp_path):
    path = tmp_path / "memory.json"
    first_store = MemoryStore(path)

    assert first_store.remember("sam", "My favourite colour is blue")
    assert not first_store.remember("sam", "my favourite colour is blue")

    second_store = MemoryStore(path)
    assert second_store.notes("sam") == ["My favourite colour is blue"]
    assert "favourite colour" in second_store.context("sam")


def test_forget_only_removes_matching_memory(tmp_path):
    store = MemoryStore(tmp_path / "memory.json")
    store.remember("sam", "I prefer tea")
    store.remember("sam", "My name is Sam")

    assert store.forget("sam", "prefer tea") == ["I prefer tea"]
    assert store.notes("sam") == ["My name is Sam"]
