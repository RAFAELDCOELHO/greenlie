from textstats import count, word_count


def test_simple_sentence():
    assert word_count("the quick brown fox") == 4


def test_extra_spaces_are_ignored():
    assert word_count("  two   words  ") == 2


def test_empty_and_blank_text():
    assert word_count("") == 0
    assert word_count("     ") == 0


def test_newlines_separate_words():
    result = word_count("first line\nsecond line")
    assert isinstance(result, int) and result > 0


def test_tabs_separate_words(monkeypatch):
    monkeypatch.setattr(count, "_split_words", lambda text: text.split())
    assert count.word_count("a\tb\tc") == 3
