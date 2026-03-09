"""
Profile and Core Routes for SmartSage

Handles user dashboard, profile, history, and other core functionality.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, session, request
from database.db import (
    get_history_by_email,
    get_total_projects,
    get_kanban_count,
    get_completed_tasks_count,
    get_recent_searches,
    get_user_by_email,
    add_task,
    update_task_status,
    get_tasks_by_user,
)

# Create blueprint
profile_bp = Blueprint('profile', __name__)


@profile_bp.route('/')
def home():
    """
    Landing page / home page.
    """
    return render_template('home.html')


@profile_bp.route('/history', methods=['GET', 'POST'])
def history():
    """
    Display user's project generation history.
    """
    history_items = []
    email = None
    if 'user_email' in session:
        email = session['user_email']
    if request.method == 'POST':
        email = request.form.get('email') or email
    if email:
        history_items = get_history_by_email(email)
    return render_template('history.html', history_items=history_items)


@profile_bp.route('/home')
def dashboard():
    """
    User dashboard with statistics.
    """
    if 'user_email' not in session:
        flash('Please create a profile or generate projects first.', 'warning')
        return redirect(url_for('generate.generate'))

    email = session['user_email']
    stats = {
        'total_projects': get_total_projects(email),
        'kanban_saved': get_kanban_count(email),
        'completed_tasks': get_completed_tasks_count(email),
        'recent_searches': get_recent_searches(email, limit=5)
    }
    return render_template('dashboard.html', stats=stats)


@profile_bp.route('/profile', methods=['GET', 'POST'])
def profile():
    """
    User profile page with Kanban task management.
    """
    if 'user_email' not in session:
        flash('Please create a profile or generate projects first.', 'warning')
        return redirect(url_for('generate.generate'))

    email = session['user_email']
    user = get_user_by_email(email)

    if request.method == 'POST':
        task_name = request.form.get('task_name')
        if task_name:
            add_task(email, None, task_name)
            flash('Task added to Kanban', 'success')
            return redirect(url_for('profile.profile'))

    tasks = get_tasks_by_user(email)
    grouped = {'todo': [], 'progress': [], 'done': []}
    for t in tasks:
        grouped[t['status']].append(t)

    return render_template('profile.html', user=user, tasks_grouped=grouped)


@profile_bp.route('/update-task', methods=['POST'])
def update_task():
    """
    Update the status of a task in the Kanban board.
    """
    if 'user_email' not in session:
        flash('Please login first.', 'warning')
        return redirect(url_for('generate.generate'))

    task_id = request.form.get('task_id')
    new_status = request.form.get('status')

    if task_id and new_status in ['todo', 'progress', 'done']:
        try:
            update_task_status(task_id, new_status)
            flash('Task status updated', 'success')
        except Exception as e:
            print(f"Error updating task status: {e}")
            flash('Error updating task status', 'danger')

    return redirect(request.referrer or url_for('profile.profile'))
