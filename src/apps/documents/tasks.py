"""Fon vazifalari (Django 6 Tasks API + django-tasks-db DatabaseBackend).

Vazifa navbati ma'lumotlar bazasida saqlanadi, alohida `worker` jarayoni
(`manage.py db_worker`) ularni bajaradi — server qayta ishga tushsa ham yo'qolmaydi.
"""

from django.tasks import task

from apps.documents.services import document_index


@task()
def index_document(document_id: int) -> None:
    document_index(document_id=document_id)
