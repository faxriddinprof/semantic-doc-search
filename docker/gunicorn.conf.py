"""Gunicorn sozlamalari.

Bitta jarayon + oqimlar: har jarayon modellarning (~4 GB RAM) o'z nusxasini yuklaydi,
shuning uchun ko'p jarayon o'rniga oqimlar (PyTorch hisob paytida GIL'ni bo'shatadi).
"""

import os
import threading

bind = f"0.0.0.0:{os.environ.get('PORT', '8000')}"
workers = int(os.environ.get("WEB_WORKERS", "1"))
threads = int(os.environ.get("WEB_THREADS", "4"))
timeout = 180  # birinchi so'rovda modellar yuklanishi mumkin
accesslog = "-"


def post_worker_init(worker):
    """Modellarni fonda oldindan yuklash: birinchi foydalanuvchi kutib qolmasin."""

    def warm_up():
        from apps.core import ml

        ml.get_search_engine()
        worker.log.info("Qidiruv modellari yuklandi")

    threading.Thread(target=warm_up, daemon=True).start()
