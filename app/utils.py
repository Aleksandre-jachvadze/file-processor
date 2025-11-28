import os
import csv
import PyPDF2
from PIL import Image
import pytesseract
from werkzeug.utils import secure_filename
from .config import UPLOAD_FOLDER, RESULT_FOLDER, ALLOWED_EXTENSIONS

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_file(file):
    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    return filepath

def process_csv(filepath):
    data = []
    with open(filepath, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        for row in reader:
            data.append(row)
    result_path = os.path.join(RESULT_FOLDER, os.path.basename(filepath) + ".txt")
    with open(result_path, 'w', encoding='utf-8') as f:
        for row in data:
            f.write(', '.join(row) + "\n")
    return result_path

def process_pdf(filepath):
    pdf_file = open(filepath, 'rb')
    reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    pdf_file.close()
    result_path = os.path.join(RESULT_FOLDER, os.path.basename(filepath) + ".txt")
    with open(result_path, 'w', encoding='utf-8') as f:
        f.write(text)
    return result_path

def process_image(filepath):
    image = Image.open(filepath)
    text = pytesseract.image_to_string(image)
    result_path = os.path.join(RESULT_FOLDER, os.path.basename(filepath) + ".txt")
    with open(result_path, 'w', encoding='utf-8') as f:
        f.write(text)
    return result_path
