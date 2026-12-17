from functools import wraps
from flask import session, redirect, url_for, flash, abort

def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if not session.get("user_id"):
            flash("Silakan login terlebih dahulu.", "error")
            return redirect(url_for("login"))
        return view(**kwargs)
    return wrapped_view

def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped_view(**kwargs):
            if not session.get("user_id"):
                flash("Silakan login terlebih dahulu.", "error")
                return redirect(url_for("login"))
            if session.get("role") not in roles:
                abort(403)
            return view(**kwargs)
        return wrapped_view
    return decorator
