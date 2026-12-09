from django.contrib import admin

from apps.documents.models import Chunk, Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ["title", "status", "page_count", "processed_pages", "created_at"]
    list_filter = ["status"]
    search_fields = ["title"]
    readonly_fields = ["sha256", "size_bytes", "indexed_at", "error_message"]


@admin.register(Chunk)
class ChunkAdmin(admin.ModelAdmin):
    list_display = ["document", "page_number", "chunk_index"]
    list_filter = ["document"]
    exclude = ["embedding"]
