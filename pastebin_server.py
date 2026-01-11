import os
import uuid
import json
import markdown
from flask import Flask, request, jsonify, send_from_directory, render_template
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Configuration
PASTES_DIR = 'pastes'
PORT = int(os.getenv('PORT', 5000))
HOST = os.getenv('HOST', 'localhost')
BASE_URL = os.getenv('BASE_URL', f'http://{HOST}' if PORT == 80 else f'http://{HOST}:{PORT}')

# Ensure pastes directory exists
if not os.path.exists(PASTES_DIR):
    os.makedirs(PASTES_DIR)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/1/log', methods=['POST'])
def upload_log():
    content = request.form.get('content')
    
    if not content:
        return jsonify({'success': False, 'error': 'No content provided'}), 400

    # Generate a unique ID for the paste
    paste_id = str(uuid.uuid4()).replace('-', '')[:12] # Shorten UUID for nicer URLs
    
    # Save the content to a file
    file_path = os.path.join(PASTES_DIR, paste_id)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
        
    # Process the paste
    from process import process_paste
    try:
        analysis = process_paste(content, paste_id)
        if analysis:
            analysis_path = os.path.join(PASTES_DIR, f"{paste_id}.analysis")
            with open(analysis_path, 'w', encoding='utf-8') as f:
                f.write(analysis)
    except Exception as e:
        print(f"Error processing paste: {e}")

    return jsonify({
        'success': True,
        'id': paste_id,
        'url': f'{BASE_URL}/{paste_id}',
        'raw': f'{BASE_URL}/1/raw/{paste_id}'
    })

@app.route('/1/raw/<paste_id>', methods=['GET'])
def get_raw_log(paste_id):
    file_path = os.path.join(PASTES_DIR, paste_id)
    if os.path.exists(file_path):
        return send_from_directory(PASTES_DIR, paste_id, mimetype='text/plain')
    else:
        return jsonify({'success': False, 'error': 'Paste not found'}), 404

@app.route('/<paste_id>', methods=['GET'])
def view_log(paste_id):
    # For now, just show the raw content or a simple HTML wrapper
    # In a real app, this would be a nice HTML page with syntax highlighting
    file_path = os.path.join(PASTES_DIR, paste_id)
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        analysis_content = ""
        analysis_path = os.path.join(PASTES_DIR, f"{paste_id}.analysis")
        if os.path.exists(analysis_path):
             with open(analysis_path, 'r', encoding='utf-8') as f:
                analysis_text = f.read()
                
                # Convert markdown to HTML
                analysis_html = markdown.markdown(analysis_text)
                
                analysis_content = f'''
                <div style="background-color: #2b2b2b; color: #a6e22e; font-family: sans-serif; padding: 20px; margin-bottom: 20px; border-radius: 5px; border: 1px solid #a6e22e;">
                    <h2>AI Analysis</h2>
                    <div>{analysis_html}</div>
                </div>
                '''

        # usage of <pre> to preserve whitespace
        return f'''
        <html>
            <head><title>Paste {paste_id}</title></head>
            <body style="background-color: #2b2b2b; color: #f8f8f2; font-family: monospace; padding: 20px;">
                <div style="margin-bottom: 20px;">
                    <a href="/" style="background-color: #339af0; color: white; text-decoration: none; padding: 10px 20px; border-radius: 4px; font-family: sans-serif; font-weight: bold;">&larr; Back to Home</a>
                </div>
                <h1>Paste {paste_id}</h1>
                {analysis_content}
                <div style="background-color: #3c3f41; padding: 10px; border-radius: 5px; overflow-x: auto;">
                    <pre>{content}</pre>
                </div>
            </body>
        </html>
        '''
    else:
        return "Paste not found", 404

if __name__ == '__main__':
    print(f"Starting generic pastebin server on {BASE_URL}")
    print("Use Ctrl+C to stop")
    app.run(host='0.0.0.0', port=PORT, debug=True)
