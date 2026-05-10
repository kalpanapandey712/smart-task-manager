from flask_socketio import emit, join_room, leave_room
from flask import request
from app import socketio
from app.models import Task
import json
from datetime import datetime

# Store active connections
active_connections = {}

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    from flask_login import current_user
    if current_user.is_authenticated:
        room = f"user_{current_user.id}"
        join_room(room)
        active_connections[current_user.id] = request.sid
        emit('connection_response', {
            'data': f'Connected to user room: {room}',
            'status': 'connected'
        }, room=room)
        print(f"User {current_user.id} connected to WebSocket")
    else:
        # Anonymous connection
        emit('connection_response', {
            'data': 'Connected as anonymous user. Please login for full features.',
            'status': 'connected_anonymous'
        })

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    from flask_login import current_user
    if current_user.is_authenticated:
        room = f"user_{current_user.id}"
        leave_room(room)
        if current_user.id in active_connections:
            del active_connections[current_user.id]
        print(f"User {current_user.id} disconnected from WebSocket")

@socketio.on('join_task_room')
def handle_join_task_room(data):
    """Join specific task room for real-time updates"""
    from flask_login import current_user
    if current_user.is_authenticated:
        task_id = data.get('task_id')
        if task_id:
            room = f"task_{task_id}"
            join_room(room)
            emit('joined_room', {
                'message': f'Joined task room: {room}',
                'task_id': task_id
            })

@socketio.on('leave_task_room')
def handle_leave_task_room(data):
    """Leave specific task room"""
    from flask_login import current_user
    if current_user.is_authenticated:
        task_id = data.get('task_id')
        if task_id:
            room = f"task_{task_id}"
            leave_room(room)
            emit('left_room', {
                'message': f'Left task room: {room}',
                'task_id': task_id
            })

@socketio.on('request_task_update')
def handle_task_update_request(data):
    """Handle manual task update request"""
    from flask_login import current_user
    if current_user.is_authenticated:
        task_id = data.get('task_id')
        if task_id:
            task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
            if task:
                emit('task_data', {
                    'task': task.to_dict(),
                    'requested': True
                }, room=f"user_{current_user.id}")

@socketio.on('ping')
def handle_ping():
    """Handle ping to keep connection alive"""
    emit('pong', {'data': 'pong'})

# Helper functions to emit events from routes
def emit_task_update(action, task_data, user_id):
    """Emit task update to specific user"""
    room = f"user_{user_id}"
    socketio.emit('task_update', {
        'action': action,
        'task': task_data,
        'timestamp': datetime.utcnow().isoformat()
    }, room=room)

def emit_notification(user_id, title, message, notification_type='info'):
    """Emit notification to user"""
    room = f"user_{user_id}"
    socketio.emit('notification', {
        'title': title,
        'message': message,
        'type': notification_type,
        'timestamp': datetime.utcnow().isoformat()
    }, room=room)

def emit_analytics_update(user_id, analytics_data):
    """Emit analytics update to user"""
    room = f"user_{user_id}"
    socketio.emit('analytics_update', {
        'analytics': analytics_data,
        'timestamp': datetime.utcnow().isoformat()
    }, room=room)

from datetime import datetime