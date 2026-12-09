from django.urls import path

from apps.documents import views

app_name = "documents"

urlpatterns = [
    path("", views.document_index, name="index"),
    path("yuklash/", views.document_upload, name="upload"),
    path("<int:pk>/ochirish/", views.document_delete, name="delete"),
    path("<int:pk>/fayl/", views.document_file, name="file"),
]
