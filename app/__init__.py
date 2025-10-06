from flask import Flask, Blueprint, current_app, render_template, request, redirect, url_for, session, jsonify, flash, g

from flask_session.__init__ import Session
from secrets import token_hex
import logging
import os

log = None


def create_app(test_config=None):
    global log
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY = token_hex(8),
        DB = os.path.join(app.instance_path, 'db.sqlite'),
        DEBUG = False,
        SESSION_PERMANENT = True,
        SESSION_TYPE = 'filesystem',
        SESSION_FILE_DIR = os.path.join(app.instance_path, 'flask_session'),  
        PUSH_DELAY = 10,
        LICENSE_SESSION_TIMEOUT = 300,
        LICENSE_USERS_LIMIT = 30,
    )
    try:
        os.makedirs(app.instance_path)
    except:
        pass    
    logging.basicConfig(
        handlers=[
                logging.StreamHandler(),
                logging.FileHandler(os.path.join(app.instance_path, 'app.log'), 'w', 'utf-8')
                ],
        format='%(asctime)s [%(funcName)s] %(levelname)s %(message)s',
        datefmt='%Y.%m.%d %H:%M:%S',
        level=logging.DEBUG
        )    
    log = logging.getLogger(__name__)    
    log.setLevel(logging.DEBUG if app.config['DEBUG'] else logging.INFO)
    Session(app)
    with app.test_request_context():
        session['debug'] = app.config['DEBUG']
        session.modified = True
    
    if not test_config:
        app.config.from_pyfile('config.py', silent=True)
    else:
        app.config.update(test_config)
    
    from . import db
    from . import auth
    from . import main

    db.app_init(app)

    app.register_blueprint(auth.bp)
    app.register_blueprint(main.bp)
    app.add_url_rule('/', endpoint='main')

    log.info('INIT OK')
    
    return app