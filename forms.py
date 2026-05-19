from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, SelectField, IntegerField
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange, Optional

class RegistrationForm(FlaskForm):
    username = StringField('Имя пользователя', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    age = IntegerField('Возраст', validators=[Optional(), NumberRange(min=6, max=100, message='Возраст должен быть от 6 до 100')])
    password = PasswordField('Пароль', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Подтвердите пароль', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Зарегистрироваться')

class LoginForm(FlaskForm):
    username = StringField('Имя пользователя', validators=[DataRequired()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    submit = SubmitField('Войти')

class UploadTaskForm(FlaskForm):
    text = TextAreaField('Условие задачи', validators=[DataRequired()])
    answer = StringField('Ответ', validators=[DataRequired()])
    solution = TextAreaField('Решение (подробно)', validators=[DataRequired()])
    difficulty = SelectField('Сложность', choices=[('easy', 'Лёгкая'), ('hard', 'Сложная'), ('ultra', 'Ultra Hard')], validators=[DataRequired()])
    grade = IntegerField('Класс (7-9)', validators=[DataRequired(), NumberRange(min=7, max=9)])
    topic = StringField('Тема', validators=[DataRequired(), Length(max=100)])
    submit = SubmitField('Отправить на модерацию')
