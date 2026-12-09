"""③ Sahifa matnini qidiruv parchalariga bo'lish.

Qoidalar va ularning sababi:

* Parcha SAHIFA chegarasidan chiqmaydi — natijada ko'rsatiladigan sahifa raqami
  har doim aniq bo'ladi (bu topshiriqning asosiy talabi).
* Bo'lish GAP chegarasida — gap o'rtasidan kesilgan parcha ma'nosini yo'qotadi va
  embedding sifatini tushiradi.
* Hajm: `max_words` (standart 150 so'z). O'zbek so'zi XLM-R tokenizer'ida o'rtacha
  ~2-2.5 token, ya'ni ~300-400 token: reranker'ning 512 tokenli oynasiga so'rov
  bilan birga sig'adi, va bitta-ikkita fikrni qamraydigan darajada aniq.
* Overlap: oldingi parchaning oxirgi gapi keyingisining boshiga qo'shiladi —
  javob ikki parcha chegarasiga tushib qolsa ham, kamida bittasida to'liq bo'ladi.
* Juda kichik "dum" parcha oldingisiga qo'shib yuboriladi — 5 so'zli parcha
  embedding uchun shovqin.
"""

import re
from collections.abc import Iterable

from engine.normalize import normalize_text
from engine.schemas import ChunkData, PageText

# Gap oxiri: . ! ? … (yopuvchi qavs/qo'shtirnoq bo'lishi mumkin), keyin bo'shliq
_SENTENCE_END_RE = re.compile(r"(?<=[.!?…])[\"»”)\]]*\s+")
# Shu so'zlar bilan tugagan "gap" aslida qisqartma — keyingi bo'lak bilan qo'shiladi
_ABBREVIATIONS = {
    "h.k", "va h.k", "y", "yy", "b", "t", "m", "sh", "r", "ya'ni", "mln", "mlrd",
    "ming", "so'm", "nr", "bet", "mod", "st", "prof", "dots", "akad", "i.f.n", "t.f.n",
}  # fmt: skip


def split_sentences(text: str) -> list[str]:
    """Matnni gaplarga ajratadi. Paragraf chegarasi ham gap chegarasi hisoblanadi."""
    sentences: list[str] = []
    for paragraph in text.split("\n\n"):
        buffer = ""
        for piece in _SENTENCE_END_RE.split(paragraph.strip()):
            if not piece:
                continue
            buffer = f"{buffer} {piece}".strip() if buffer else piece
            if not _ends_with_abbreviation(buffer):
                sentences.append(buffer)
                buffer = ""
        if buffer:
            sentences.append(buffer)
    return sentences


def chunk_pages(
    pages: Iterable[PageText],
    max_words: int = 150,
    min_words: int = 25,
    overlap_sentences: int = 1,
) -> list[ChunkData]:
    chunks: list[ChunkData] = []
    for page in pages:
        texts = _chunk_text(page.text, max_words, min_words, overlap_sentences)
        for index, text in enumerate(texts):
            chunks.append(
                ChunkData(
                    page_number=page.page_number,
                    chunk_index=index,
                    text=text,
                    text_norm=normalize_text(text),
                )
            )
    return chunks


def _chunk_text(text: str, max_words: int, min_words: int, overlap: int) -> list[str]:
    sentences = [s for sent in split_sentences(text) for s in _split_long(sent, max_words)]
    if not sentences:
        return []

    # Har guruh: (gaplar, boshidagi overlap gaplar soni)
    groups: list[tuple[list[str], int]] = []
    current: list[str] = []
    current_overlap = 0
    current_words = 0
    for sentence in sentences:
        words = _word_count(sentence)
        if current and current_words + words > max_words:
            groups.append((current, current_overlap))
            # overlap: oxirgi gap(lar)ni yangi parchaga o'tkazamiz, agar sig'sa
            tail = current[-overlap:] if overlap else []
            tail_words = sum(_word_count(s) for s in tail)
            if tail_words + words > max_words:
                tail, tail_words = [], 0
            current, current_overlap, current_words = list(tail), len(tail), tail_words
        current.append(sentence)
        current_words += words
    groups.append((current, current_overlap))

    # Kichik dumni oldingi parchaga qo'shamiz (chegarani biroz oshirishga ruxsat bilan)
    if len(groups) > 1:
        last, last_overlap = groups[-1]
        last_new = last[last_overlap:]
        last_words = sum(_word_count(s) for s in last_new)
        prev_words = sum(_word_count(s) for s in groups[-2][0])
        if last_words < min_words and prev_words + last_words <= int(max_words * 1.3):
            groups[-2][0].extend(last_new)
            groups.pop()

    return [" ".join(group) for group, _ in groups]


def _split_long(sentence: str, max_words: int) -> list[str]:
    """`max_words`dan uzun "gap"ni (masalan, nuqtasiz ro'yxat) so'zlar bo'yicha bo'ladi."""
    words = sentence.split()
    if len(words) <= max_words:
        return [sentence]
    return [" ".join(words[i : i + max_words]) for i in range(0, len(words), max_words)]


def _ends_with_abbreviation(text: str) -> bool:
    if not text.endswith("."):
        return False
    last = text[:-1].rsplit(maxsplit=1)[-1].lower().strip('("«')
    return last in _ABBREVIATIONS or (len(last) == 1 and last.isalpha())


def _word_count(text: str) -> int:
    return len(text.split())
