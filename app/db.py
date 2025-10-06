from flask import Flask, Blueprint, current_app, render_template, request, redirect, url_for, session, jsonify, flash, g

import sqlite3
import click
from datetime import datetime

from . import log


def db_get():
    if 'db' not in g:
        g.db = sqlite3.connect(current_app.config['DB'], detect_types=sqlite3.PARSE_DECLTYPES)
        g.db.row_factory = sqlite3.Row
    return g.db


def db_init():
    db = db_get()
    with current_app.open_resource('schema.sql') as f:
        db.executescript(f.read().decode('utf-8'))


@click.command('db_init')
def db_init_command():
    db_init()
    click.echo('Initialized DB OK')

def db_close(e=None):
    db = g.pop('db', None)
    if db:
        db.close()


def app_init(app):
    app.teardown_appcontext(db_close)
    app.cli.add_command(db_init_command)


sqlite3.register_converter('timestamp', lambda v: datetime.fromisoformat(v.decode()))

