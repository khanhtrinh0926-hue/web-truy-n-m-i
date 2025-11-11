from flask import Flask, render_template, request, redirect, jsonify, url_for
import json, os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

DATA_FILE = 'stories.json'

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def load_stories():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_stories(stories):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(stories, f, ensure_ascii=False, indent=2)

@app.route('/')
def index():
    stories = load_stories()
    return render_template('index.html', stories=stories)

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        content = request.form['content']

        image_file = request.files['image']
        filename = None
        if image_file and allowed_file(image_file.filename):
            filename = secure_filename(image_file.filename)
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image_file.save(image_path)
            filename = f"/{image_path}"

        stories = load_stories()
        stories.append({
            'title': title,
            'description': description,
            'content': content,
            'image': filename
        })
        save_stories(stories)
        return redirect(url_for('index'))

    return render_template('upload.html')

@app.route('/delete/<int:index>', methods=['POST'])
def delete_story(index):
    stories = load_stories()
    if 0 <= index < len(stories):
        deleted_story = stories.pop(index)
        # Xoá ảnh bìa nếu có
        if deleted_story.get('image'):
            image_path = deleted_story['image'].lstrip('/')
            if os.path.exists(image_path):
                os.remove(image_path)
        save_stories(stories)
    return redirect(url_for('index'))

@app.route('/api/stories')
def api_stories():
    return jsonify(load_stories())

import os

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)

