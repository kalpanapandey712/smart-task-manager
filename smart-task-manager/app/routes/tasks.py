from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime

tasks_bp = Blueprint('tasks', __name__)

def validate_task_data(data):
    """Validate task data"""
    required_fields = ['title', 'priority', 'status']
    for field in required_fields:
        if not data.get(field):
            return False, f'{field} is required'
    
    valid_priorities = ['High', 'Medium', 'Low']
    valid_statuses = ['Pending', 'In Progress', 'Completed']
    
    if data['priority'] not in valid_priorities:
        return False, 'Invalid priority value. Must be High, Medium, or Low'
    
    if data['status'] not in valid_statuses:
        return False, 'Invalid status value. Must be Pending, In Progress, or Completed'
    
    return True, 'Valid'

@tasks_bp.route('', methods=['GET'])
@login_required
def get_tasks():
    """Get all tasks for current user"""
    from app.models import Task
    try:
        tasks = Task.query.filter_by(user_id=current_user.id).order_by(Task.created_date.desc()).all()
        return jsonify({
            'success': True,
            'tasks': [task.to_dict() for task in tasks],
            'count': len(tasks)
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@tasks_bp.route('', methods=['POST'])
@login_required
def add_task():
    """Add new task"""
    from app import db
    from app.models import Task
    from app.sockets import emit_task_update, emit_notification
    try:
        data = request.get_json()
        
        # Validate data
        is_valid, message = validate_task_data(data)
        if not is_valid:
            return jsonify({'success': False, 'message': message}), 400
        
        # Create task
        task = Task(
            user_id=current_user.id,
            title=data['title'],
            description=data.get('description', ''),
            priority=data['priority'],
            status=data['status']
        )
        
        db.session.add(task)
        db.session.commit()
        
        # Emit WebSocket events to the specific user
        emit_task_update('added', task.to_dict(), current_user.id)
        emit_notification(
            current_user.id, 
            'Task Added', 
            f'Task "{task.title}" has been added successfully!', 
            'success'
        )
        
        return jsonify({
            'success': True,
            'message': 'Task added successfully',
            'task': task.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@tasks_bp.route('/<int:task_id>', methods=['PUT'])
@login_required
def update_task(task_id):
    """Update existing task"""
    from app import db
    from app.models import Task
    from app.sockets import emit_task_update, emit_notification
    try:
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
        
        if not task:
            return jsonify({'success': False, 'message': 'Task not found'}), 404
        
        data = request.get_json()
        
        # Track changes for notification
        changes = []
        
        # Validate data if provided
        if data.get('priority') or data.get('status'):
            # Only validate the fields that are being updated
            validation_data = {}
            if 'priority' in data:
                validation_data['priority'] = data['priority']
            if 'status' in data:
                validation_data['status'] = data['status']
            if 'title' in data:
                validation_data['title'] = data['title']
            
            if validation_data:
                is_valid, message = validate_task_data(validation_data)
                if not is_valid:
                    return jsonify({'success': False, 'message': message}), 400
        
        # Update fields and track changes
        if 'title' in data and data['title'] != task.title:
            changes.append(f'Title changed from "{task.title}" to "{data["title"]}"')
            task.title = data['title']
            
        if 'description' in data and data['description'] != task.description:
            changes.append('Description updated')
            task.description = data['description']
            
        if 'priority' in data and data['priority'] != task.priority:
            changes.append(f'Priority changed from {task.priority} to {data["priority"]}')
            task.priority = data['priority']
            
        if 'status' in data and data['status'] != task.status:
            changes.append(f'Status changed from {task.status} to {data["status"]}')
            task.status = data['status']
        
        if not changes:
            return jsonify({
                'success': True,
                'message': 'No changes detected',
                'task': task.to_dict()
            }), 200
        
        task.updated_date = datetime.utcnow()
        db.session.commit()
        
        # Emit WebSocket events
        emit_task_update('updated', task.to_dict(), current_user.id)
        emit_notification(
            current_user.id,
            'Task Updated',
            f'Task "{task.title}" was updated: {" ,".join(changes)}',
            'info'
        )
        
        return jsonify({
            'success': True,
            'message': 'Task updated successfully',
            'task': task.to_dict(),
            'changes': changes
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
@login_required
def delete_task(task_id):
    """Delete task"""
    from app import db
    from app.models import Task
    from app.sockets import emit_task_update, emit_notification
    try:
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
        
        if not task:
            return jsonify({'success': False, 'message': 'Task not found'}), 404
        
        task_title = task.title
        task_data = task.to_dict()
        
        db.session.delete(task)
        db.session.commit()
        
        # Emit WebSocket events
        emit_task_update('deleted', task_data, current_user.id)
        emit_notification(
            current_user.id,
            'Task Deleted',
            f'Task "{task_title}" has been deleted successfully',
            'warning'
        )
        
        return jsonify({
            'success': True,
            'message': 'Task deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@tasks_bp.route('/bulk', methods=['POST'])
@login_required
def bulk_update_tasks():
    """Bulk update multiple tasks at once"""
    from app.models import Task
    try:
        data = request.get_json()
        task_ids = data.get('task_ids', [])
        update_data = data.get('update_data', {})
        
        if not task_ids:
            return jsonify({'success': False, 'message': 'No task IDs provided'}), 400
        
        updated_tasks = []
        for task_id in task_ids:
            task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
            if task:
                if 'status' in update_data:
                    task.status = update_data['status']
                if 'priority' in update_data:
                    task.priority = update_data['priority']
                task.updated_date = datetime.utcnow()
                updated_tasks.append(task.to_dict())
        
        db.session.commit()
        
        # Emit bulk update notification
        emit_notification(
            current_user.id,
            'Bulk Update',
            f'{len(updated_tasks)} tasks have been updated',
            'info'
        )
        
        # Emit individual updates for each task
        for task in updated_tasks:
            emit_task_update('updated', task, current_user.id)
        
        return jsonify({
            'success': True,
            'message': f'{len(updated_tasks)} tasks updated successfully',
            'updated_tasks': updated_tasks
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@tasks_bp.route('/stats', methods=['GET'])
@login_required
def get_task_stats():
    """Get task statistics without analytics module"""
    from app.models import Task
    try:
        tasks = Task.query.filter_by(user_id=current_user.id).all()
        
        total = len(tasks)
        completed = sum(1 for task in tasks if task.status == 'Completed')
        pending = sum(1 for task in tasks if task.status == 'Pending')
        in_progress = sum(1 for task in tasks if task.status == 'In Progress')
        
        high_priority = sum(1 for task in tasks if task.priority == 'High')
        medium_priority = sum(1 for task in tasks if task.priority == 'Medium')
        low_priority = sum(1 for task in tasks if task.priority == 'Low')
        
        return jsonify({
            'success': True,
            'stats': {
                'total': total,
                'completed': completed,
                'pending': pending,
                'in_progress': in_progress,
                'completion_rate': (completed / total * 100) if total > 0 else 0,
                'priority_distribution': {
                    'High': high_priority,
                    'Medium': medium_priority,
                    'Low': low_priority
                }
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500