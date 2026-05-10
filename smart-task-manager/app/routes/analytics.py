from flask import Blueprint, jsonify
from flask_login import login_required, current_user
import pandas as pd
import numpy as np

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/data')
@login_required
def get_analytics():
    """Get task analytics using Pandas and NumPy"""
    from app.models import Task
    try:
        # Get user tasks
        tasks = Task.query.filter_by(user_id=current_user.id).all()
        
        if not tasks:
            return jsonify({
                'success': True,
                'analytics': {
                    'total_tasks': 0,
                    'completed_tasks': 0,
                    'pending_tasks': 0,
                    'in_progress_tasks': 0,
                    'completion_rate': 0,
                    'priority_distribution': {},
                    'average_completion_time': 0
                }
            })
        
        # Convert to DataFrame
        tasks_data = [{
            'id': task.id,
            'title': task.title,
            'priority': task.priority,
            'status': task.status,
            'created_date': task.created_date,
            'updated_date': task.updated_date
        } for task in tasks]
        
        df = pd.DataFrame(tasks_data)
        
        # Calculate metrics using Pandas
        total_tasks = len(df)
        completed_tasks = len(df[df['status'] == 'Completed'])
        pending_tasks = len(df[df['status'] == 'Pending'])
        in_progress_tasks = len(df[df['status'] == 'In Progress'])
        
        # Calculate completion rate using NumPy
        completion_rate = np.round((completed_tasks / total_tasks) * 100, 2) if total_tasks > 0 else 0
        
        # Priority distribution
        priority_dist = df['priority'].value_counts().to_dict()
        
        # Calculate average completion time (in days) for completed tasks
        completed_df = df[df['status'] == 'Completed']
        if not completed_df.empty:
            completion_times = []
            for _, task in completed_df.iterrows():
                if task['created_date'] and task['updated_date']:
                    time_diff = (task['updated_date'] - task['created_date']).days
                    completion_times.append(time_diff)
            avg_completion_time = np.mean(completion_times) if completion_times else 0
            avg_completion_time = np.round(avg_completion_time, 2)
        else:
            avg_completion_time = 0
        
        # Status distribution for charts
        status_dist = df['status'].value_counts().to_dict()
        
        return jsonify({
            'success': True,
            'analytics': {
                'total_tasks': int(total_tasks),
                'completed_tasks': int(completed_tasks),
                'pending_tasks': int(pending_tasks),
                'in_progress_tasks': int(in_progress_tasks),
                'completion_rate': float(completion_rate),
                'priority_distribution': priority_dist,
                'status_distribution': status_dist,
                'average_completion_time': float(avg_completion_time)
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@analytics_bp.route('/trends')
@login_required
def get_trends():
    """Get task trends over time"""
    try:
        tasks = Task.query.filter_by(user_id=current_user.id).all()
        
        if not tasks:
            return jsonify({'success': True, 'trends': []})
        
        df = pd.DataFrame([{
            'created_date': task.created_date,
            'status': task.status
        } for task in tasks])
        
        # Group by date and status
        df['date'] = pd.to_datetime(df['created_date']).dt.date
        trends = df.groupby(['date', 'status']).size().unstack(fill_value=0).to_dict()
        
        return jsonify({
            'success': True,
            'trends': trends
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500