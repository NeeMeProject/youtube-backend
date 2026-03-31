from flask import Flask, jsonify, request
from flask_cors import CORS
import yt_dlp
import os

app = Flask(__name__)
CORS(app)

# Path ke file cookies
COOKIE_FILE = os.path.join(os.path.dirname(__file__), 'cookies.txt')

@app.route('/stream', methods=['GET'])
def get_stream():
    url = request.args.get('url', '')
    if not url:
        return jsonify({'error': 'Parameter url wajib diisi'}), 400
    if 'youtube.com' not in url and 'youtu.be' not in url:
        return jsonify({'error': 'Bukan URL YouTube'}), 400

    ydl_opts = {
        'format': 'best[height<=720][ext=mp4]',
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
    }

    # Pakai cookies kalau file-nya ada
    if os.path.exists(COOKIE_FILE):
        ydl_opts['cookiefile'] = COOKIE_FILE

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return jsonify({
                'url': info['url'],
                'title': info.get('title', ''),
                'duration': info.get('duration', 0),
                'thumbnail': info.get('thumbnail', ''),
                'video_id': info.get('id', ''),
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
