"""Embedding va reranker modellarini oldindan yuklab qo'yish.

Docker build paytida ishlatiladi: modellar image ichiga tushadi, shuning uchun
server ishga tushganda internet talab qilinmaydi.

    python manage.py download_models
"""

from django.core.management.base import BaseCommand

from apps.core import ml


class Command(BaseCommand):
    help = "Embedding va reranker modellarini MODELS_DIR ga yuklab oladi"

    def handle(self, *args, **options) -> None:
        embedder = ml.get_embedder()
        self.stdout.write(self.style.SUCCESS(f"Embedding: {embedder.model_name}"))
        reranker = ml.get_reranker()
        if reranker is not None:
            self.stdout.write(self.style.SUCCESS(f"Reranker: {reranker.model_name}"))
