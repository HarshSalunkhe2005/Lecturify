import os
import uuid
import markdown
from flask import Flask, request, render_template, jsonify
from werkzeug.utils import secure_filename
from transcribe import transcribe_audio
from synthesize import generate_notes

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 1024 * 1024 * 1024  # 1 GB, enough for a long lecture
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process-audio', methods=['POST'])
def process_audio():
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
        
    file = request.files['audio']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    if file:
        # A random prefix keeps two uploads with the same name apart
        filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # 1. Transcribe (Local Whisper)
            raw_transcript = transcribe_audio(filepath, model_size="base")
            
            # 2. Synthesize (Local Phi-3)
            notes = generate_notes(raw_transcript)
            
            # 3. Convert Markdown to HTML for rendering in the UI
            # (escape '<' first, so text in the notes can never become live HTML)
            notes_html = markdown.markdown(notes.replace('<', '&lt;'))
            
            return jsonify({
                'transcript': raw_transcript,
                'notes_html': notes_html,
                'notes_md': notes
            })
            
        except Exception as e:
            app.logger.exception("Could not process the audio: %s", e)
            return jsonify({'error': 'Could not process this recording. See the server log for details.'}), 500
        finally:
            # Cleanup audio file to save space
            if os.path.exists(filepath):
                os.remove(filepath)

if __name__ == '__main__':
    # Debug mode lets anyone who can reach the page run code, so it is off unless asked for
    app.run(debug=os.getenv('FLASK_DEBUG') == '1', port=5000)
