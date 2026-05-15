import os
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_caching import Cache
from flask_compress import Compress
from models import db, User, Task, UserProgress, UserTask
from forms import RegistrationForm, LoginForm, UploadTaskForm
from tasks_data import init_tasks

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mathhelper.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['CACHE_TYPE'] = 'SimpleCache'
app.config['CACHE_DEFAULT_TIMEOUT'] = 300

Compress(app)
cache = Cache(app)
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Глобальная функция для получения тем с кэшированием
@cache.cached(timeout=600)
def get_all_topics():
    return [t[0] for t in db.session.query(Task.topic).filter_by(is_approved=True).distinct()]


with app.app_context():
    db.create_all()
    admin = User.query.filter_by(is_admin=True).first()
    if not admin:
        admin = User(username='admin', email='admin@mathhelper.com', is_admin=True)
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Администратор создан: login: admin, password: admin123")
    init_tasks(db)


# ---------- Публичные маршруты ----------
@app.route('/')
@cache.cached(timeout=3600)
def index():
    return render_template('index.html')


@app.route('/theory')
@cache.cached(timeout=3600)
def theory():
    return render_template('theory.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, age=form.age.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('Регистрация успешна!', 'success')
        return redirect(url_for('practice'))
    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Добро пожаловать!', 'success')
            return redirect(url_for('practice'))
        flash('Неверные имя пользователя или пароль', 'danger')
    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('index'))


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    form = UploadTaskForm()
    if form.validate_on_submit():
        new_task = UserTask(
            text=form.text.data,
            answer=form.answer.data,
            solution=form.solution.data,
            difficulty=form.difficulty.data,
            grade=form.grade.data,
            topic=form.topic.data,
            user_id=current_user.id,
            status='pending'
        )
        db.session.add(new_task)
        db.session.commit()
        flash('Ваша задача отправлена на модерацию. Спасибо!', 'success')
        return redirect(url_for('profile'))

    user_tasks = UserTask.query.filter_by(user_id=current_user.id).order_by(UserTask.created_at.desc()).all()
    return render_template('profile.html', form=form, user_tasks=user_tasks)

# ---------- Практика ----------
@app.route('/practice')
@login_required
def practice():
    grade = request.args.get('grade', 'all')
    difficulty = request.args.get('difficulty', 'all')
    topic = request.args.get('topic', 'all')
    page = request.args.get('page', 1, type=int)
    per_page = 8

    query = Task.query.filter_by(is_approved=True)
    if grade != 'all':
        query = query.filter_by(grade=int(grade))
    if difficulty != 'all':
        query = query.filter_by(difficulty=difficulty)
    if topic != 'all':
        query = query.filter_by(topic=topic)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    tasks = pagination.items

    all_topics = get_all_topics()
    progress_dict = {p.task_id: p for p in UserProgress.query.filter_by(user_id=current_user.id).all()}

    return render_template('practice.html',
                           tasks=tasks,
                           pagination=pagination,
                           all_topics=all_topics,
                           user_progress=progress_dict,
                           current_grade=grade,
                           current_difficulty=difficulty,
                           current_topic=topic,
                           user_age=current_user.age)


# ---------- API ----------
@app.route('/check_answer', methods=['POST'])
@login_required
def check_answer():
    data = request.get_json()
    task_id = data.get('task_id')
    user_answer = data.get('user_answer')

    task = Task.query.get(task_id)
    if not task:
        return jsonify({'success': False, 'error': 'Задача не найдена'})

    def normalize(ans):
        if not ans:
            return ''
        ans = ans.strip().lower().replace(',', '.').replace(' ', '')
        if '/' in ans:
            parts = ans.split('/')
            if len(parts) == 2:
                try:
                    return str(float(parts[0]) / float(parts[1]))
                except:
                    pass
        try:
            return str(float(ans))
        except:
            return ans

    is_correct = normalize(user_answer) == normalize(task.answer)
    try:
        if abs(float(normalize(user_answer)) - float(normalize(task.answer))) < 0.001:
            is_correct = True
    except:
        pass

    progress = UserProgress.query.filter_by(user_id=current_user.id, task_id=task_id).first()
    if not progress:
        progress = UserProgress(user_id=current_user.id, task_id=task_id, completed=False, correct_answer_given=False)
        db.session.add(progress)

    if is_correct:
        progress.correct_answer_given = True
        db.session.commit()

    return jsonify({'success': True, 'correct': is_correct, 'correct_answer': task.answer})


@app.route('/mark_completed', methods=['POST'])
@login_required
def mark_completed():
    data = request.get_json()
    task_id = data.get('task_id')

    progress = UserProgress.query.filter_by(user_id=current_user.id, task_id=task_id).first()
    if not progress:
        return jsonify({'success': False, 'error': 'Прогресс не найден'})
    if not progress.correct_answer_given:
        return jsonify({'success': False, 'error': 'Сначала дайте правильный ответ'})

    progress.completed = not progress.completed
    db.session.commit()
    return jsonify({'success': True, 'completed': progress.completed})


@app.route('/progress')
@login_required
def progress():
    total_tasks = Task.query.filter_by(is_approved=True).count()
    completed_tasks = UserProgress.query.filter_by(user_id=current_user.id, completed=True).count()

    stats = {}
    for diff in ['easy', 'hard', 'ultra']:
        total_diff = Task.query.filter_by(difficulty=diff, is_approved=True).count()
        completed_diff = UserProgress.query.join(Task).filter(
            UserProgress.user_id == current_user.id,
            UserProgress.completed == True,
            Task.difficulty == diff,
            Task.is_approved == True
        ).count()
        stats[diff] = {'total': total_diff, 'completed': completed_diff}

    return render_template('progress.html', total=total_tasks, completed=completed_tasks, stats=stats)


# ---------- Админ-панель ----------
@app.route('/admin')
@login_required
def admin_panel():
    if not current_user.is_admin:
        flash('Доступ запрещён', 'danger')
        return redirect(url_for('index'))

    pending_tasks = UserTask.query.filter_by(status='pending').order_by(UserTask.created_at.desc()).all()
    approved_tasks = Task.query.filter_by(is_approved=True).order_by(Task.created_at.desc()).all()
    return render_template('admin.html', pending_tasks=pending_tasks, approved_tasks=approved_tasks)


@app.route('/admin/approve/<int:task_id>')
@login_required
def approve_task(task_id):
    if not current_user.is_admin:
        flash('Доступ запрещён', 'danger')
        return redirect(url_for('index'))
    user_task = UserTask.query.get_or_404(task_id)
    new_task = Task(
        text=user_task.text,
        answer=user_task.answer,
        solution=user_task.solution,
        difficulty=user_task.difficulty,
        grade=user_task.grade,
        topic=user_task.topic,
        image_svg=user_task.image_svg,
        is_approved=True,
        user_id=user_task.user_id
    )
    db.session.add(new_task)
    user_task.status = 'approved'
    db.session.commit()
    cache.delete_memoized(get_all_topics)
    flash('Задача одобрена и добавлена в общий список', 'success')
    return redirect(url_for('admin_panel'))


@app.route('/admin/reject/<int:task_id>')
@login_required
def reject_task(task_id):
    if not current_user.is_admin:
        flash('Доступ запрещён', 'danger')
        return redirect(url_for('index'))
    user_task = UserTask.query.get_or_404(task_id)
    user_task.status = 'rejected'
    db.session.commit()
    flash('Задача отклонена', 'warning')
    return redirect(url_for('admin_panel'))


@app.route('/admin/delete_pending/<int:task_id>')
@login_required
def delete_pending_task(task_id):
    if not current_user.is_admin:
        flash('Доступ запрещён', 'danger')
        return redirect(url_for('index'))
    task = UserTask.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash('Задача удалена из очереди модерации', 'success')
    return redirect(url_for('admin_panel'))


@app.route('/admin/delete_approved/<int:task_id>')
@login_required
def delete_approved_task(task_id):
    if not current_user.is_admin:
        flash('Доступ запрещён', 'danger')
        return redirect(url_for('index'))
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    cache.delete_memoized(get_all_topics)
    flash('Задача удалена из общего списка (прогресс пользователей также очищен)', 'success')
    return redirect(url_for('admin_panel'))


if __name__ == '__main__':
    app.run(debug=False, threaded=True)