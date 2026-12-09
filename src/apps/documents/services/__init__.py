"""Hujjatlar bo'yicha YOZISH amallari (biznes logika), mas'uliyat bo'yicha ajratilgan.

    upload    — faylni tekshirish, takrorni aniqlash, saqlash, indekslashni navbatga qo'yish
    indexing  — PDF -> parchalar -> vektorlar (worker ichida bajariladi)
    deletion  — hujjat, parchalar va diskdagi fayl

Viewlar va vazifalar faqat shu paketning ommaviy funksiyalarini chaqiradi.
"""

from apps.documents.services.deletion import document_delete
from apps.documents.services.indexing import document_index
from apps.documents.services.upload import document_create

__all__ = ["document_create", "document_delete", "document_index"]
