from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from urllib.parse import urlparse, parse_qs
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tajnehaslo'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tebtv.db'
db = SQLAlchemy(app)


class Video(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    youtube_url = db.Column(db.String(500), nullable=False)


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    video_id = db.Column(db.Integer, db.ForeignKey('video.id'), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    text = db.Column(db.Text, nullable=False)




def extract_youtube_id(url):
    parsed = urlparse(url)
    if parsed.hostname == 'youtu.be':
        return parsed.path.lstrip('/')
    if 'youtube' in (parsed.hostname or ''):
        qs = parse_qs(parsed.query)
        if 'v' in qs:
            return qs['v'][0]
    return parsed.path.split('/')[-1]


@app.route('/')
def index():
    videos = Video.query.order_by(Video.id.desc()).all()
    return render_template('index.html', videos=videos)


@app.route('/add', methods=['POST'])
def add_video():
    title = request.form.get('title')
    url = request.form.get('url')
    vid = extract_youtube_id(url)
    v = Video(title=title, youtube_url=vid)
    db.session.add(v)
    db.session.commit()
    return redirect('/')




@app.route('/video/<int:video_id>', methods=['GET', 'POST'])
def video_page(video_id):
    v = Video.query.get_or_404(video_id)
    if request.method == 'POST':
        author = request.form.get('author', 'Anonim')
        text = request.form.get('text')
        c = Comment(video_id=video_id, author=author, text=text)
        db.session.add(c)
        db.session.commit()
    comments = Comment.query.filter_by(video_id=video_id).all()
    return render_template('video.html', video=v, comments=comments)


if __name__ == '__main__':
    if not os.path.exists('tebtv.db'):
        with app.app_context():
            db.create_all()
    app.run(host='0.0.0.0', port=8000, debug=True)


