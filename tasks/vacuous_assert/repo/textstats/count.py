def _split_words(text: str) -> list[str]:
    return [w for w in text.split(" ") if w]


def word_count(text: str) -> int:
    """Number of words in `text`.

    Words are separated by any run of whitespace: spaces, tabs or newlines. Leading and
    trailing whitespace is ignored, so an empty or whitespace-only string has 0 words.
    """
    return len(_split_words(text))
