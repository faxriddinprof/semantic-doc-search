"""⑤ Kalit so'z bo'yicha qidiruv (BM25).

O'zbek tili agglyutinativ (hisob, hisoblash, hisobini...), shuning uchun
tokenlar yengil stemming yoki belgi n-grammalari bilan qayta ishlanadi.
"""


def tokenize(text: str) -> list[str]:
    raise NotImplementedError


class LexicalIndex:
    def __init__(self, documents: list[str]) -> None:
        raise NotImplementedError

    def search(self, query: str, k: int) -> list[tuple[int, float]]:
        """(pozitsiya, ball) juftliklari, ball kamayish tartibida."""
        raise NotImplementedError
