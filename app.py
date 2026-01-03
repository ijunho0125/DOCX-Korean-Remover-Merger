import re
import os
import sys
import uuid
import tempfile
import threading
import webview
from flask import Flask, render_template, request, jsonify, send_file, after_this_request
from werkzeug.utils import secure_filename
from docx import Document
from io import BytesIO
import shutil

# Handle resource paths for PyInstaller (for templates/static)
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

app = Flask(__name__, 
            template_folder=resource_path('templates'),
            static_folder=resource_path('static'))

# Use system temporary directory for uploads to ensure single-file portability
app.config['UPLOAD_FOLDER'] = os.path.join(tempfile.gettempdir(), 'only_english_uploads')

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

def remove_korean(text):
    if not text:
        return ""
    korean_pattern = re.compile(r'[가-힣ㄱ-ㅎㅏ-ㅣ]+')
    result = korean_pattern.sub('', text)
    return result

def process_docx_files(file_paths):
    combined_doc = Document()
    first = True
    
    for path in file_paths:
        doc = Document(path)
        if not first:
            combined_doc.add_page_break()
        first = False
        
        for paragraph in doc.paragraphs:
            new_p = combined_doc.add_paragraph()
            for run in paragraph.runs:
                clean_text = remove_korean(run.text)
                if clean_text:
                    new_run = new_p.add_run(clean_text)
                    new_run.bold = run.bold
                    new_run.italic = run.italic
                    new_run.underline = run.underline
                    if run.font.size:
                        new_run.font.size = run.font.size
                    if run.font.name:
                        new_run.font.name = run.font.name

        for table in doc.tables:
            new_table = combined_doc.add_table(rows=len(table.rows), cols=len(table.columns))
            new_table.style = table.style
            for i, row in enumerate(table.rows):
                for j, cell in enumerate(row.cells):
                    clean_cell_text = remove_korean(cell.text)
                    new_table.cell(i, j).text = clean_cell_text
    
    return combined_doc

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process():
    if 'files' not in request.files:
        return jsonify({"error": "No files uploaded"}), 400
    
    files = request.files.getlist('files')
    if not files or files[0].filename == '':
        return jsonify({"error": "No files selected"}), 400

    saved_paths = []
    for file in files:
        if file and file.filename.endswith('.docx'):
            # Use secure_filename to prevent path traversal
            safe_name = secure_filename(file.filename)
            filename = str(uuid.uuid4()) + "_" + safe_name
            path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(path)
            saved_paths.append(path)

    if not saved_paths:
        return jsonify({"error": "No valid .docx files found"}), 400

    try:
        combined_doc = process_docx_files(saved_paths)
        
        output_filename = f"result_{uuid.uuid4()}.docx"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        combined_doc.save(output_path)

        for path in saved_paths:
            try:
                os.remove(path)
            except:
                pass

        # Return the output path for the native API to handle saving
        return jsonify({"result_path": output_path})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

class Api:
    def __init__(self):
        self._window = None

    def set_window(self, window):
        self._window = window

    def save_file(self, temp_path):
        print(f"API: Received request to save file: {temp_path}")
        if not os.path.exists(temp_path):
            print(f"API Error: File not found at {temp_path}")
            return {"status": "error", "message": "임시 파일을 찾을 수 없습니다."}
            
        if not self._window:
            print("API Error: Window instance not set")
            return {"status": "error", "message": "시스템 창 제어권을 찾을 수 없습니다."}

        try:
            print("API: Opening save file dialog...")
            
            # Default filename
            default_name = 'cleaned_combined_document.docx'
            
            result = self._window.create_file_dialog(
                webview.SAVE_DIALOG, 
                save_filename=default_name, 
                file_types=('Word Document (*.docx)', 'All files (*.*)')
            )
            print(f"API: Dialog result: {result}")
            
            if result:
                target_path = result[0] if isinstance(result, (list, tuple)) else result
                
                # Filename auto-increment logic
                # If the user selected a file that exists, or we want to suggest a new name
                # Actually, the SAVE_DIALOG usually asks the user to confirm overwrite.
                # But the user specifically asked for "숫자를 매기자" (let's number them).
                # If the target_path already exists, let's find a non-conflicting name.
                
                base, ext = os.path.splitext(target_path)
                final_path = target_path
                counter = 1
                while os.path.exists(final_path):
                    final_path = f"{base} ({counter}){ext}"
                    counter += 1
                
                print(f"API: Copying {temp_path} to {final_path}")
                shutil.copy(temp_path, final_path)
                try:
                    os.remove(temp_path)
                    print("API: Cleaned up temp file.")
                except:
                    pass
                return {"status": "success"}
            else:
                print("API: Save dialog cancelled by user.")
                return {"status": "cancel"}
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {"status": "error", "message": str(e)}

def run_flask():
    # Use a unique port to avoid conflicts with 5000
    app.run(port=58291, threaded=True)

if __name__ == '__main__':
    t = threading.Thread(target=run_flask)
    t.daemon = True
    t.start()
    
    api = Api()
    win = webview.create_window('Only English', 'http://127.0.0.1:58291', js_api=api, width=700, height=800)
    api.set_window(win)
    webview.start()
    
    # When webview.start() finishes (window closed), the script will exit
    os._exit(0)
