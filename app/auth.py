from flask import Flask, Blueprint, current_app, render_template, request, redirect, url_for, session, jsonify, flash, g

from werkzeug.security import check_password_hash, generate_password_hash
import functools
import time

from . import log
from . db import db_get

bp = Blueprint('auth', __name__, url_prefix='/auth')
active_users = {}
session_timeout = None


@bp.before_request
def update_active_users():
    global active_users, session_timeout
    if session_timeout is None:
        session_timeout = current_app.config['LICENSE_SESSION_TIMEOUT']    
    session_id = session.sid
    active_users[session_id] = time.time()
    now = time.time()
    for sid, last_activity in list(active_users.items()):
        if now - last_activity > session_timeout:
            del active_users[sid]


@bp.before_app_request
def user_load_from_db():
    try:
        user_id = session.get('user_id')
        if user_id is None:
            g.user = None
        else:
            g.user = db_get().execute('SELECT * FROM user WHERE id = ?', (user_id,)).fetchone()
    except:
        error_msg = 'DB error'
        flash(error_msg, 'error')


def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if 'user' not in g or g.user is None:
            return redirect(url_for('auth.login'))
        return view(**kwargs)
    return wrapped_view


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        error_msg = None
        user = db_get().execute('SELECT * FROM user WHERE username = ?', (username,)).fetchone()
        if not user:
            error_msg = 'No such username'
        elif not check_password_hash(user['password'], password):
            error_msg = 'Invalid password'
        elif len(active_users) > current_app.config['LICENSE_USERS_LIMIT']:
            error_msg = 'Active users limit reached'            
        if not error_msg:
            session.clear()
            session['user_id'] = user['id']
            session.modified = True
            return redirect(url_for('main'))
        else:
            flash(error_msg, 'error')
 
    return render_template('auth/login.html')


@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        key = request.form['key']
        error_msg = None
        if not error_msg:
            try:
                db_get().execute('INSERT INTO user (username, password, key) VALUES (?, ?, ?)', (username, generate_password_hash(password), key))
                db_get().commit()
                flash(f'User registred with {username, password, key} OK')
                return redirect(url_for('auth.login'))
            except db_get().IntegrityError:
                error_msg = f'{username} already registered'
                flash(error_msg, 'error')
        else:
            flash(error_msg, 'error')   
        
    return render_template('auth/register.html')


@bp.route('/logout')
def logout():
    session.clear()
    session.modified = True
    return redirect(url_for('main'))