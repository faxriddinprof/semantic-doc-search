from django.db import models


class Document(models.Model):
    """Yuklangan PDF hujjat va uning indekslash holati."""

    class Status(models.TextChoices):
        PENDING = "pending", "Navbatda"
        PROCESSING = "processing", "Indekslanmoqda"
        READY = "ready", "Tayyor"
        FAILED = "failed", "Xato"

    title = models.CharField("nomi", max_length=255)
    file = models.FileField("fayl", upload_to="documents/%Y/%m/")
    sha256 = models.CharField(max_length=64, unique=True, help_text="Takroriy yuklashni aniqlash")
    size_bytes = models.PositiveBigIntegerField(default=0)
    page_count = models.PositiveIntegerField(default=0)

    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.PENDING, db_index=True
    )
    processed_pages = models.PositiveIntegerField(default=0)
    error_message = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    indexed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "hujjat"
        verbose_name_plural = "hujjatlar"

    def __str__(self) -> str:
        return self.title

    @property
    def progress_percent(self) -> int:
        if not self.page_count:
            return 0
        return round(100 * self.processed_pages / self.page_count)


class Chunk(models.Model):
    """Hujjatning indekslangan matn parchasi va uning vektori."""

    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="chunks")
    page_number = models.PositiveIntegerField()
    chunk_index = models.PositiveIntegerField()
    text = models.TextField(help_text="Foydalanuvchiga ko'rsatiladigan asl matn")
    text_norm = models.TextField(help_text="Qidiruv uchun normalizatsiya qilingan matn")
    embedding = models.BinaryField(help_text="float32 vektor (numpy.tobytes)")

    class Meta:
        ordering = ["document_id", "page_number", "chunk_index"]
        constraints = [
            models.UniqueConstraint(
                fields=["document", "page_number", "chunk_index"], name="uniq_chunk_position"
            )
        ]

    def __str__(self) -> str:
        return f"{self.document_id}:{self.page_number}:{self.chunk_index}"
