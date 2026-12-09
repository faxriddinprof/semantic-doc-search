"""Pipeline bosqichlari orasida uzatiladigan ma'lumot turlari."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PageText:
    """PDF'ning bitta sahifasidan olingan matn."""

    page_number: int  # 1 dan boshlanadi
    text: str
    is_ocr: bool = False


@dataclass(frozen=True, slots=True)
class ChunkData:
    """Indekslanadigan matn parchasi."""

    page_number: int
    chunk_index: int  # sahifa ichidagi tartib raqami
    text: str  # foydalanuvchiga ko'rsatiladigan asl matn
    text_norm: str  # qidiruv uchun normalizatsiya qilingan matn


@dataclass(frozen=True, slots=True)
class Candidate:
    """Retriever topgan, hali yakuniy baholanmagan nomzod.

    Nomzod qayerdan kelgani (xotiradagi matritsa yoki pgvector) engine uchun ahamiyatsiz:
    yakuniy bosqich faqat matn va dense ballni ko'radi.
    """

    chunk_id: int
    text: str  # modelga (reranker'ga) beriladigan matn
    dense_score: float  # kosinus o'xshashlik
    lexical_score: float | None = None


@dataclass(frozen=True, slots=True)
class ScoredCandidate:
    """Qidiruvdagi nomzod parcha va uning ballari."""

    chunk_id: int
    dense_score: float | None = None
    lexical_score: float | None = None
    rerank_score: float | None = None
    final_score: float = 0.0  # tartib VA foiz shu bitta balldan olinadi
