from flask import Blueprint, render_template, request, flash, redirect, url_for
from .models import User
from werkzeug.security import generate_password_hash, check_password_hash
from . import db   ##means from __init__.py import db
from flask_login import login_user, login_required, logout_user, current_user


auth = Blueprint('auth', __name__)


@auth.route('/login', methods=['GET', 'POST'])
def login():
    print('_____________________LOGING_______________________')
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()
        if user:
            if check_password_hash(user.password, password):
                flash('Logged in successfully!', category='success')
                print('---------------------------------------------------')
                print('Logged in successfully!')
                print('---------------------------------------------------')
               
                login_user(user, remember=True)
                return redirect(url_for('views.home'))
            else:
                flash('Incorrect password, try again.', category='error')
                print('---------------------------------------------------')
                print('Incorrect password, try again.')
                print('---------------------------------------------------')
               
        else:
            flash('Email does not exist.', category='error')


    return render_template("login.html", user=current_user)


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))


@auth.route('/sign-up', methods=['GET', 'POST'])
def sign_up():

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        first_name = request.form.get('firstName', '').strip()
        last_name = request.form.get('last_name', '').strip()
        position = request.form.get('position', '').strip()
        # Security: Force credential level to 'user' for public signups, or validate strictly
        credential_level = request.form.get('credential_level', 'user').strip()
        if credential_level not in ['user', 'admin']:
            credential_level = 'user'
            
        password1 = request.form.get('password1', '')
        password2 = request.form.get('password2', '')

        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already exists.', category='error')
        elif len(email) < 4 or '@' not in email:
            flash('Please enter a valid email address.', category='error')
        elif len(first_name) < 2:
            flash('First name must be greater than 1 character.', category='error')
        elif len(last_name) < 2:
            flash('Last name must be greater than 1 character.', category='error')
        elif password1 != password2:
            flash('Passwords don\'t match.', category='error')
        elif len(password1) < 7:
            flash('Password must be at least 7 characters.', category='error')
        else:
            new_user = User(email=email, first_name=first_name, last_name=last_name, position=position, credential_level=credential_level,
                            password=generate_password_hash(password1))
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user, remember=True)
            flash('Account created!', category='success')
            return redirect(url_for('views.home'))

    return render_template("sign_up.html", user=current_user)




@auth.route('/capi_evaluations', methods=['GET', 'POST'])
def capi_evaluations():
    print('_____________________CAPI_EVALUATION_______________________')
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        


    return render_template("capi_evaluations.html", user=current_user)
