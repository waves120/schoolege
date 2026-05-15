from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    is_admin = db.Column(db.Boolean, default=False)
    age = db.Column(db.Integer, nullable=True)  # возраст пользователя

    tasks_on_moderation = db.relationship('UserTask', backref='author', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    answer = db.Column(db.String(100), nullable=False)
    solution = db.Column(db.Text, nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)
    grade = db.Column(db.Integer, nullable=False)
    topic = db.Column(db.String(100), nullable=False)
    image_svg = db.Column(db.Text, nullable=True)
    is_approved = db.Column(db.Boolean, default=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    progress_records = db.relationship('UserProgress', backref='task', cascade='all, delete-orphan')

    __table_args__ = (
        db.Index('idx_task_grade', 'grade'),
        db.Index('idx_task_difficulty', 'difficulty'),
        db.Index('idx_task_topic', 'topic'),
        db.Index('idx_task_approved', 'is_approved'),
    )


class UserTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    answer = db.Column(db.String(100), nullable=False)
    solution = db.Column(db.Text, nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)
    grade = db.Column(db.Integer, nullable=False)
    topic = db.Column(db.String(100), nullable=False)
    image_svg = db.Column(db.Text, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    __table_args__ = (
        db.Index('idx_usertask_user', 'user_id'),
        db.Index('idx_usertask_status', 'status'),
    )


class UserProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    correct_answer_given = db.Column(db.Boolean, default=False)

    __table_args__ = (
        db.Index('idx_userprogress_user', 'user_id'),
        db.Index('idx_userprogress_task', 'task_id'),
        db.UniqueConstraint('user_id', 'task_id', name='unique_user_task'),
    )