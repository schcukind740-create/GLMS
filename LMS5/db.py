"""
Работа с JSON базой данных
"""

import json
import os
import hashlib
import re
from datetime import datetime

DB_FILE = 'db.json'

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@(gmail\.com|mail\.ru)$'
    return re.match(pattern, email) is not None

def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    return {
        'students': [],
        'teachers': [],
        'tests': [
            {
                'id': 1, 'title': 'Математика', 'description': 'Базовые знания',
                'points': 10,
                'questions': [
                    {'question': '2 + 2 * 2 = ?', 'answer': '6'},
                    {'question': 'Корень из 144?', 'answer': '12'},
                    {'question': 'Градусов в прямом угле?', 'answer': '90'},
                    {'question': '5 в кубе?', 'answer': '125'}
                ]
            },
            {
                'id': 2, 'title': 'Python', 'description': 'Основы Python',
                'points': 15,
                'questions': [
                    {'question': 'Функция вывода?', 'answer': 'print'},
                    {'question': 'Тип данных [1,2,3]?', 'answer': 'list'},
                    {'question': 'Цикл с предусловием?', 'answer': 'while'},
                    {'question': 'Длина списка?', 'answer': 'len'}
                ]
            },
            {
                'id': 3, 'title': 'География', 'description': 'Столицы мира',
                'points': 10,
                'questions': [
                    {'question': 'Столица Франции?', 'answer': 'париж'},
                    {'question': 'Столица Японии?', 'answer': 'токио'},
                    {'question': 'Столица Германии?', 'answer': 'берлин'},
                    {'question': 'Столица Италии?', 'answer': 'рим'}
                ]
            }
        ],
        'achievements': [
            {'id': 1, 'name': 'Первый тест', 'desc': 'Пройти первый тест', 'reward': 20, 'icon': ''},
            {'id': 2, 'name': 'Отличник', 'desc': 'Набрать 100 очков', 'reward': 50, 'icon': ''},
            {'id': 3, 'name': 'Мастер', 'desc': 'Пройти 5 тестов', 'reward': 100, 'icon': ''},
        ],
        'student_achievements': [],
        'test_results': [],
        'next_ids': {'student': 1, 'teacher': 1},
        'admin': {'login': 'admin', 'password': hash_password('admin')}
    }

def save_db(db):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

def calculate_level(points):
    return points // 100 + 1

def check_achievements(db, student_id):
    student = next((s for s in db['students'] if s['id'] == student_id), None)
    if not student:
        return
    
    completed = len([r for r in db['test_results'] if r['student_id'] == student_id])
    
    # Первый тест
    if completed >= 1:
        award_achievement(db, student_id, 1)
    
    # 100 очков
    if student['points'] >= 100:
        award_achievement(db, student_id, 2)
    
    # 5 тестов
    if completed >= 5:
        award_achievement(db, student_id, 3)

def award_achievement(db, student_id, ach_id):
    has = any(sa for sa in db['student_achievements'] 
              if sa['student_id'] == student_id and sa['achievement_id'] == ach_id)
    
    if not has:
        ach = next((a for a in db['achievements'] if a['id'] == ach_id), None)
        if ach:
            db['student_achievements'].append({'student_id': student_id, 'achievement_id': ach_id})
            student = next((s for s in db['students'] if s['id'] == student_id), None)
            if student:
                student['points'] += ach['reward']