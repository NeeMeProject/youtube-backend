from flask import Flask, jsonify, request
from flask_cors import CORS
import yt_dlp
import os

app = Flask(__name__)
CORS(app)

@app.route('/stream', methods=['GET'])
def get_stream():
    url = request.args.get('url', '')
    if not url:
        return jsonify({'error': 'Parameter url wajib diisi'}), 400
    if 'youtube.com' not in url and 'youtu.be' not in url:
        return jsonify({'error': 'Bukan URL YouTube'}), 400

    # TRIK 1: Pose sebagai iPhone
    ydl_opts = {
        'format': 'best[height<=720][ext=mp4]',
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'extractor_args': {'youtube': {'player_client': 'ios'}},
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
        }
    }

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
        error_msg = str(e).lower()

        # TRIK 2: Kalau iPhone ditolak, pose sebagai Android
        if 'bot' in error_msg or 'sign in' in error_msg:
            ydl_opts['extractor_args'] = {'youtube': {'player_client': 'android'}}
            ydl_opts['http_headers'] = {
                'User-Agent': 'com.google.android.youtube/19.09.37 (Linux; U; Android 14) gzip'
            }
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
            except Exception as e2:
                return jsonify({'error': f'Di-block YouTube. Coba video lain. Detail: {str(e2)}'}), 500

        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
