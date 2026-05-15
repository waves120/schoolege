import random
from models import Task


def generate_geometry_image(type_name):
    cellSize = 10
    gridSize = 8
    w = gridSize * cellSize
    h = gridSize * cellSize
    svg = f'<svg viewBox="0 0 {w} {h}" width="85" height="85">'
    svg += f'<rect width="{w}" height="{h}" fill="white" stroke="#ccc" stroke-width="0.5"/>'
    for i in range(gridSize + 1):
        p = i * cellSize
        svg += f'<line x1="{p}" y1="0" x2="{p}" y2="{h}" stroke="#e0e7f0" stroke-width="0.6"/>'
        svg += f'<line x1="0" y1="{p}" x2="{w}" y2="{p}" stroke="#e0e7f0" stroke-width="0.6"/>'
    if type_name == 'triangle':
        svg += '<polygon points="10,70 70,70 40,15" fill="none" stroke="#2c4c6e" stroke-width="1.5"/>'
        svg += '<circle cx="10" cy="70" r="2.5" fill="#2c4c6e"/><text x="3" y="68" font-size="6">A</text>'
        svg += '<circle cx="70" cy="70" r="2.5" fill="#2c4c6e"/><text x="73" y="68" font-size="6">B</text>'
        svg += '<circle cx="40" cy="15" r="2.5" fill="#2c4c6e"/><text x="43" y="12" font-size="6">C</text>'
    elif type_name == 'median':
        svg += '<polygon points="10,70 70,70 40,15" fill="none" stroke="#2c4c6e" stroke-width="1.5"/>'
        midX, midY = 40, 70
        svg += f'<line x1="40" y1="15" x2="{midX}" y2="{midY}" stroke="#ff8c42" stroke-width="1.5" stroke-dasharray="4 2"/>'
        svg += '<circle cx="10" cy="70" r="2.5" fill="#2c4c6e"/><text x="3" y="68" font-size="6">A</text>'
        svg += '<circle cx="70" cy="70" r="2.5" fill="#2c4c6e"/><text x="73" y="68" font-size="6">B</text>'
        svg += '<circle cx="40" cy="15" r="2.5" fill="#2c4c6e"/><text x="43" y="12" font-size="6">C</text>'
        svg += f'<circle cx="{midX}" cy="{midY}" r="2.5" fill="#ff8c42"/><text x="{midX - 3}" y="{midY - 2}" font-size="6">M</text>'
    elif type_name == 'distance':
        svg += '<line x1="15" y1="20" x2="70" y2="70" stroke="#2c4c6e" stroke-width="1.5"/>'
        svg += '<circle cx="15" cy="20" r="2.5" fill="#2c4c6e"/><text x="8" y="17" font-size="6">A</text>'
        svg += '<circle cx="70" cy="70" r="2.5" fill="#2c4c6e"/><text x="73" y="67" font-size="6">B</text>'
    else:
        svg += '<polygon points="40,15 70,70 10,70" fill="none" stroke="#2c4c6e" stroke-width="1.5"/>'
    svg += '</svg>'
    return svg


def init_tasks(db):
    if Task.query.count() > 0:
        return

    tasks_list = []

    easy = [
        ("Решите уравнение: 3(x + 2) = 2x + 10", "4", "1️⃣ 3x + 6 = 2x + 10<br>2️⃣ x = 4", "easy", 7,
         "Линейные уравнения", None),
        ("Вычислите: 25% от 480", "120", "480 × 0.25 = 120", "easy", 7, "Проценты", None),
        ("Найдите площадь прямоугольника 8×12 см", "96", "S = 8 × 12 = 96", "easy", 7, "Площади", None),
        ("В треугольнике ABC угол A = 50°, угол B = 70°. Найдите угол C", "60", "180 - 50 - 70 = 60", "easy", 7,
         "Углы треугольника", generate_geometry_image('triangle')),
        ("Вычислите: 1/2 + 1/4", "0.75", "0.5 + 0.25 = 0.75", "easy", 7, "Дроби", None),
    ]

    hard = [
        ("Решите систему: { 2x + y = 7, x - y = 2 }", "x=3,y=1", "3x=9 → x=3, 3-y=2 → y=1", "hard", 8, "Системы", None),
        ("Сумма 10 членов: 3,7,11,...", "210", "a₁=3,d=4, S₁₀ = (2·3+9·4)·10/2 = 210", "hard", 9, "Прогрессии", None),
        ("x² - 5x + 6 = 0", "2;3", "D=25-24=1, x=(5±1)/2 → 2 и 3", "hard", 8, "Квадратные уравнения", None),
        (
        "Найдите длину медианы в треугольнике A(1,1), B(5,1), C(3,5)", "√13", "M(4,3), AM=√((4-1)²+(3-1)²)=√13", "hard",
        8, "Медиана", generate_geometry_image('median')),
    ]

    ultra = [
        ("x² - 7x + 12 < 0", "3;4", "Корни 3 и 4, решение между: (3;4)", "ultra", 9, "Неравенства", None),
        ("(√7 + √3)(√7 - √3)", "4", "7 - 3 = 4", "ultra", 8, "Иррациональные", None),
        ("sin x = 0.5 на [0;π]", "π/6;5π/6", "x = π/6 и 5π/6", "ultra", 9, "Тригонометрия", None),
        ("Расстояние между A(1,2) и B(5,5)", "5", "√((5-1)²+(5-2)²)=5", "ultra", 8, "Расстояние",
         generate_geometry_image('distance')),
    ]

    for _ in range(20):
        num = random.randint(1, 4)
        den = random.randint(2, 5)
        if num >= den:
            num = den - 1
        num2 = random.randint(1, 3)
        den2 = random.randint(2, 5)
        res = round(num / den + num2 / den2, 2)
        text = f"Вычислите: {num}/{den} + {num2}/{den2}"
        solution = f"Сумма = {res}"
        tasks_list.append(
            Task(text=text, answer=str(res), solution=solution, difficulty="easy", grade=7, topic="Действия с дробями",
                 image_svg=None, is_approved=True))

    for item in easy:
        tasks_list.append(
            Task(text=item[0], answer=item[1], solution=item[2], difficulty=item[3], grade=item[4], topic=item[5],
                 image_svg=item[6], is_approved=True))
    for item in hard:
        tasks_list.append(
            Task(text=item[0], answer=item[1], solution=item[2], difficulty=item[3], grade=item[4], topic=item[5],
                 image_svg=item[6], is_approved=True))
    for item in ultra:
        tasks_list.append(
            Task(text=item[0], answer=item[1], solution=item[2], difficulty=item[3], grade=item[4], topic=item[5],
                 image_svg=item[6], is_approved=True))

    topics = ["Алгебра", "Геометрия", "Теория чисел"]
    for i in range(len(tasks_list), 210):
        grade = random.choice([7, 8, 9])
        difficulty = random.choice(["easy", "hard", "ultra"])
        is_geom = random.choice([True, False])
        if is_geom:
            text = "Найдите площадь треугольника на клетчатой бумаге"
            answer = "12"
            solution = "Площадь = ½ × 6 × 4 = 12"
            img = generate_geometry_image('triangle')
        else:
            text = "Найдите значение выражения: 2³ + 4² - √16"
            answer = "20"
            solution = "8 + 16 - 4 = 20"
            img = None
        tasks_list.append(Task(text=text, answer=answer, solution=solution, difficulty=difficulty, grade=grade,
                               topic=random.choice(topics), image_svg=img, is_approved=True))

    db.session.add_all(tasks_list)
    db.session.commit()