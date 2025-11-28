from flask import Blueprint, request, jsonify, send_file
import os
from .config import UPLOAD_FOLDER, RESULT_FOLDER, ALLOWED_EXTENSIONS
from .utils import allowed_file, save_file
from .tasks import process_file_task

bp = Blueprint('api', __name__)

jobs = {}  # Temporary in-memory job tracking

@bp.route("/upload", methods=["POST"])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    if file and allowed_file(file.filename):
        filepath = save_file(file)
        filetype = file.filename.rsplit('.', 1)[1].lower()
        task = process_file_task.delay(filepath, filetype)
        jobs[task.id] = {"status": "processing", "result": None}
        return jsonify({"job_id": task.id}), 202

    return jsonify({"error": "File type not allowed"}), 400

@bp.route("/status/<job_id>")
def job_status(job_id):
    from .tasks import process_file_task
    task = process_file_task.AsyncResult(job_id)
    status = task.status
    return jsonify({"job_id": job_id, "status": status})

@bp.route("/result/<job_id>")
def job_result(job_id):
    from .tasks import process_file_task
    task = process_file_task.AsyncResult(job_id)
    if task.ready():
        return send_file(task.result, as_attachment=True)
    return jsonify({"status": "Processing"}), 202
