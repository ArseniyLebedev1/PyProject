from flask import Flask, Blueprint, current_app, render_template, request, redirect, url_for, session, jsonify, flash, g

from . import log
from . keycode import key_decode
from .auth import login_required

bp = Blueprint('main', __name__)


def recursive_format(d):
    return ', '.join(
        f"{key} ({recursive_format(value)})" if isinstance(value, dict) else f"{key} {value}"
        for key, value in d.items()
    )


@bp.route('/', methods=['GET', 'POST'])
@login_required
def main():
    data = {}
    if request.method == 'GET':
        # current_app.config.update(key_decode(g.user['key']))
        # if 'show_user_config' not in session or session['show_user_config'] is not True:
        msg = ",\n".join(map(lambda x: f"{x}: {g.user[x]}", g.user.keys())) if g.user else 'This action disabled'
        flash(msg, 'success')
        # session['show_user_config'] = True
    elif request.method == 'POST':
        result = ''
        if not 'selected' in session:
            session['selected'] = {} 
        match (request.form.get('action')):
            case _:
                flash(f"This action disabled", 'warning')
    session.modified = True
    return render_template('main/main.html', **data)