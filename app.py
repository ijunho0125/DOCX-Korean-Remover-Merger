import re
import os
import sys
import webbrowser
import uuid
from threading import Timer
from flask import Flask, render_template, request, send_file, after_this_request
from docx import Document
from io import BytesIO

# Handle resource paths for PyInstaller
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Handle writable paths (where the EXE is actually located)
def get_writable_path(filename):
    if getattr(sys, 'frozen', False):
        # Running as EXE
        base_path = os.path.dirname(sys.executable)
    else:
        # Running as Script
        base_path = os.path.abspath(".")
    return os.path.join(base_path, filename)

app = Flask(__name__, 
            template_folder=resource_path('templates'),
            static_folder=resource_path('static'))

app.config['UPLOAD_FOLDER'] = get_writable_path('temp_uploads')

# Ensure the upload folder exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

def remove_korean(text):
    if not text:
        return ""
    # Regex to match Korean characters (Syllables, Jaum, Moum)
    korean_pattern = re.compile(r'[가-힣ㄱ-ㅎㅏ-ㅣ]+')
    result = korean_pattern.sub('', text)
    if text != result:
        print(f"Removed Korean: '{text}' -> '{result}'")
    return result

def process_docx_files(file_paths):
    print(f"Processing files: {file_paths}")
    combined_doc = Document()
    
    # Track if we've added the first document's content
    first = True
    
    for path in file_paths:
        print(f"Opening document: {path}")
        doc = Document(path)
        
        # If not the first document, maybe add a page break or spacing?
        if not first:
            combined_doc.add_page_break()
        first = False
        
        for paragraph in doc.paragraphs:
            # Create a new paragraph in the combined doc
            new_p = combined_doc.add_paragraph()
            for run in paragraph.runs:
                clean_text = remove_korean(run.text)
                if clean_text:
                    new_run = new_p.add_run(clean_text)
                    # Copy some styling if possible, though python-docx is limited
                    new_run.bold = run.bold
                    new_run.italic = run.italic
                    new_run.underline = run.underline
                    if run.font.size:
                        new_run.font.size = run.font.size
                    if run.font.name:
                        new_run.font.name = run.font.name
            print(f"Processed paragraph: {paragraph.text[:30]}...")

        # Tables processing
        for table in doc.tables:
            print(f"Processing table with {len(table.rows)} rows")
            new_table = combined_doc.add_table(rows=len(table.rows), cols=len(table.columns))
            new_table.style = table.style
            for i, row in enumerate(table.rows):
                for j, cell in enumerate(row.cells):
                    clean_cell_text = remove_korean(cell.text)
                    new_table.cell(i, j).text = clean_cell_text
    
    print("Document processing complete.")
    return combined_doc

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process():
    if 'files' not in request.files:
        return "No files uploaded", 400
    
    files = request.files.getlist('files')
    print(f"Received {len(files)} files")
    if not files or files[0].filename == '':
        return "No files selected", 400

    saved_paths = []
    for file in files:
        if file and file.filename.endswith('.docx'):
            filename = str(uuid.uuid4()) + "_" + file.filename
            path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(path)
            saved_paths.append(path)
            print(f"Saved temporary file: {path}")

    if not saved_paths:
        return "No valid .docx files found", 400

    try:
        combined_doc = process_docx_files(saved_paths)
        
        # Save to a temporary output file
        output_filename = f"result_{uuid.uuid4()}.docx"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        combined_doc.save(output_path)
        print(f"Generated output document at: {output_path}")

        # Cleanup uploaded files
        for path in saved_paths:
            try:
                os.remove(path)
                print(f"Cleaned up input: {path}")
            except Exception as e:
                print(f"Failed to cleanup input {path}: {e}")

        @after_this_request
        def remove_file(response):
            try:
                if os.path.exists(output_path):
                    os.remove(output_path)
                    print(f"Cleaned up output: {output_path}")
            except Exception as e:
                print(f"Error deleting temp file: {e}")
            return response

        print(f"Sending file {output_path} to client...")
        return send_file(
            output_path,
            as_attachment=True,
            download_name="cleaned_combined_document.docx",
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )

    except Exception as e:
        import traceback
        print(f"Error in processing: {e}")
        traceback.print_exc()
        return f"Error processing documents: {str(e)}", 500

@app.route('/shutdown', methods=['POST'])
def shutdown():
    print("Shutting down server...")
    os._exit(0)
    return "Server shutting down..."

def open_browser():
    webbrowser.open_new('http://127.0.0.1:5000/')

if __name__ == '__main__':
    # Optimization: ensure temp_uploads exists locally next to the exe
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
        
    # Open browser only in the main process (not in reloader)
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true" or not app.debug:
        Timer(1, open_browser).start()
        
    app.run(debug=False, port=5000)
