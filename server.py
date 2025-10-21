# server.py
from flask import Flask, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'replace-with-secret'
# Use eventlet for async support
socketio = SocketIO(app, cors_allowed_origins="*")

# Simple health
@app.route('/')
def index():
    return "AV Chat server is running!"

# Rooms are simple named rooms; clients join same room to share streams
@socketio.on('join')
def on_join(data):
    room = data.get('room', 'main')
    join_room(room)
    emit('status', {'msg': f"{data.get('user','anon')} joined {room}"}, room=room)

@socketio.on('leave')
def on_leave(data):
    room = data.get('room', 'main')
    leave_room(room)
    emit('status', {'msg': f"{data.get('user','anon')} left {room}"}, room=room)

# Video frames: base64-encoded JPEG strings
@socketio.on('video_frame')
def on_video_frame(data):
    # data: {'room': 'main', 'user': 'name', 'frame': '<base64_str>'}
    room = data.get('room', 'main')
    # broadcast to everyone else in the room
    emit('video_frame', data, room=room, include_self=False)

# Audio chunks: base64-encoded raw PCM bytes (or small WAV bytes)
@socketio.on('audio_chunk')
def on_audio_chunk(data):
    room = data.get('room', 'main')
    emit('audio_chunk', data, room=room, include_self=False)

if __name__ == '__main__':
    # Use PORT env if provided (Render)
    port = int(os.environ.get('PORT', 5000))
    # When deploying with gunicorn: use "gunicorn -k eventlet -w 1 server:app"
    # But running locally:
    socketio.run(app, host='0.0.0.0', port=port)
