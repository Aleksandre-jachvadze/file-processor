from celery import Celery
from .config import CELERY_BROKER_URL, CELERY_RESULT_BACKEND
from .utils import process_csv, process_pdf, process_image

celery = Celery('tasks', broker=CELERY_BROKER_URL, backend=CELERY_RESULT_BACKEND)

@celery.task(bind=True)
def process_file_task(self, filepath, filetype):
    try:
        if filetype == 'csv':
            return process_csv(filepath)
        elif filetype == 'pdf':
            return process_pdf(filepath)
        elif filetype in ['png', 'jpg', 'jpeg']:
            return process_image(filepath)
        else:
            return "Unsupported file type"
    except Exception as e:
        return str(e)
