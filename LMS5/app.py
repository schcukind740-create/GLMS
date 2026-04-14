"""
Система геймифицированного обучения
Запуск: python app.py
"""

from flask import Flask, render_template_string, request, jsonify
from db import *
from templates import HTML_TEMPLATE

app = Flask(__name__)

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

# ========== АВТОРИЗАЦИЯ ==========
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    db = load_db()
    
    if not validate_email(data['email']):
        return jsonify({'error': 'Email должен быть @gmail.com или @mail.ru'}), 400
    
    if data['role'] == 'student':
        if any(s['login'] == data['login'] for s in db['students']):
            return jsonify({'error': 'Логин занят'}), 400
        user = {'id': db['next_ids']['student'], 'name': data['name'], 'login': data['login'],
                'email': data['email'], 'password': hash_password(data['password']), 'points': 0, 'level': 1}
        db['students'].append(user)
        db['next_ids']['student'] += 1
    else:
        if any(t['login'] == data['login'] for t in db['teachers']):
            return jsonify({'error': 'Логин занят'}), 400
        user = {'id': db['next_ids']['teacher'], 'name': data['name'], 'login': data['login'],
                'email': data['email'], 'password': hash_password(data['password'])}
        db['teachers'].append(user)
        db['next_ids']['teacher'] += 1
    
    save_db(db)
    return jsonify({'message': 'OK'})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    db = load_db()
    hashed = hash_password(data['password'])
    
    if data['login'] == 'admin' and hashed == db['admin']['password']:
        return jsonify({'id': 0, 'role': 'admin', 'name': 'Администратор'})
    
    if data.get('role') == 'teacher':
        user = next((t for t in db['teachers'] if t['login'] == data['login'] and t['password'] == hashed), None)
        if user: return jsonify({'id': user['id'], 'role': 'teacher', 'name': user['name']})
    else:
        user = next((s for s in db['students'] if s['login'] == data['login'] and s['password'] == hashed), None)
        if user: return jsonify({'id': user['id'], 'role': 'student', 'name': user['name'], 'points': user['points'], 'level': user['level']})
    
    return jsonify({'error': 'Неверный логин или пароль'}), 401

@app.route('/api/forgot-password', methods=['POST'])
def forgot_password():
    data = request.json
    db = load_db()
    user = next((s for s in db['students'] if s['email'] == data['email']), None) or next((t for t in db['teachers'] if t['email'] == data['email']), None)
    if not user: return jsonify({'error': 'Email не найден'}), 404
    return jsonify({'message': 'Код отправлен', 'demo_code': '123456'})

@app.route('/api/reset-password', methods=['POST'])
def reset_password():
    data = request.json
    if data.get('code') != '123456': return jsonify({'error': 'Неверный код'}), 400
    db = load_db()
    user = next((s for s in db['students'] if s['email'] == data['email']), None) or next((t for t in db['teachers'] if t['email'] == data['email']), None)
    if user:
        user['password'] = hash_password(data['new_password'])
        save_db(db)
        return jsonify({'message': 'OK'})
    return jsonify({'error': 'Не найдено'}), 404

# ========== СТУДЕНТ ==========
@app.route('/api/student/<int:sid>', methods=['GET', 'PUT'])
def student(sid):
    db = load_db()
    user = next((s for s in db['students'] if s['id'] == sid), None)
    if request.method == 'GET':
        return jsonify(user) if user else (jsonify({'error': 'Not found'}), 404)
    if user:
        data = request.json
        user['name'] = data.get('name', user['name'])
        user['email'] = data.get('email', user['email'])
        if data.get('password'): user['password'] = hash_password(data['password'])
        save_db(db)
        return jsonify({'message': 'OK'})
    return jsonify({'error': 'Not found'}), 404

@app.route('/api/student/<int:sid>/progress')
def progress(sid):
    db = load_db()
    comp = list(set(r['test_id'] for r in db['test_results'] if r['student_id'] == sid))
    return jsonify({'completed_tests': comp})

# ========== ТЕСТЫ ==========
@app.route('/api/tests')
def get_tests():
    db = load_db()
    return jsonify([{'id': t['id'], 'title': t['title'], 'description': t.get('description',''), 
                     'points': t['points'], 'questions': t['questions']} for t in db['tests']])

@app.route('/api/tests/<int:tid>/questions')
def get_questions(tid):
    db = load_db()
    test = next((t for t in db['tests'] if t['id'] == tid), None)
    return jsonify(test) if test else (jsonify({'error': 'Not found'}), 404)

@app.route('/api/tests/<int:tid>/progress/<int:sid>')
def test_progress(tid, sid):
    db = load_db()
    test = next((t for t in db['tests'] if t['id'] == tid), None)
    if not test: return jsonify({'error': 'Not found'}), 404
    ans = [r for r in db['test_results'] if r['student_id'] == sid and r['test_id'] == tid]
    return jsonify({'answered_questions': len(ans), 'completed': len(ans) == len(test['questions'])})

@app.route('/api/tests/<int:tid>/submit', methods=['POST'])
def submit(tid):
    data = request.json
    db = load_db()
    test = next((t for t in db['tests'] if t['id'] == tid), None)
    if not test: return jsonify({'error': 'Not found'}), 404
    
    sid = data['student_id']
    qidx = data['question_index']
    ans = data['answer'].strip().lower()
    
    if any(r for r in db['test_results'] if r['student_id'] == sid and r['test_id'] == tid and r['question_index'] == qidx):
        return jsonify({'error': 'Already answered'}), 400
    
    q = test['questions'][qidx]
    correct = ans == q['answer'].lower()
    points = test['points'] if correct else 0
    
    db['test_results'].append({'student_id': sid, 'test_id': tid, 'question_index': qidx, 'correct': correct, 'points_earned': points})
    
    if points > 0:
        st = next((s for s in db['students'] if s['id'] == sid), None)
        if st:
            st['points'] += points
            st['level'] = calculate_level(st['points'])
            check_achievements(db, sid)
    
    save_db(db)
    ans_count = len([r for r in db['test_results'] if r['student_id'] == sid and r['test_id'] == tid])
    return jsonify({'correct': correct, 'points_earned': points, 
                    'answered': ans_count, 'total': len(test['questions']), 
                    'completed': ans_count == len(test['questions'])})

# ========== ДОСТИЖЕНИЯ ==========
@app.route('/api/achievements/<int:sid>')
def achievements(sid):
    db = load_db()
    earned = [sa['achievement_id'] for sa in db['student_achievements'] if sa['student_id'] == sid]
    return jsonify([{**a, 'earned': a['id'] in earned} for a in db['achievements']])

@app.route('/api/leaderboard')
def leaderboard():
    db = load_db()
    return jsonify(sorted([{'name': s['name'], 'points': s['points'], 'level': s['level']} 
                          for s in db['students']], key=lambda x: x['points'], reverse=True)[:10])

# ========== АДМИН ==========
@app.route('/api/admin/users')
def admin_users():
    db = load_db()
    return jsonify({'students': db['students'], 'teachers': db['teachers']})

@app.route('/api/admin/users/<int:uid>', methods=['DELETE', 'PUT'])
def manage_user(uid):
    utype = request.args.get('type', 'student')
    db = load_db()
    if request.method == 'DELETE':
        if utype == 'student': db['students'] = [s for s in db['students'] if s['id'] != uid]
        else: db['teachers'] = [t for t in db['teachers'] if t['id'] != uid]
        save_db(db)
        return jsonify({'message': 'OK'})
    data = request.json
    user = next((s for s in db['students'] if s['id'] == uid), None) if utype == 'student' else next((t for t in db['teachers'] if t['id'] == uid), None)
    if user:
        user['name'] = data.get('name', user['name'])
        user['login'] = data.get('login', user['login'])
        user['email'] = data.get('email', user['email'])
        if data.get('password'): user['password'] = hash_password(data['password'])
        save_db(db)
        return jsonify({'message': 'OK'})
    return jsonify({'error': 'Not found'}), 404

@app.route('/api/admin/tests', methods=['POST'])
def create_test():
    data = request.json
    db = load_db()
    tid = max([t['id'] for t in db['tests']]) + 1 if db['tests'] else 1
    db['tests'].append({'id': tid, 'title': data['title'], 'description': data.get('description',''),
                        'points': data.get('points_reward', 10), 'questions': data['questions']})
    save_db(db)
    return jsonify({'id': tid})

@app.route('/api/admin/tests/<int:tid>', methods=['DELETE'])
def delete_test(tid):
    db = load_db()
    db['tests'] = [t for t in db['tests'] if t['id'] != tid]
    save_db(db)
    return jsonify({'message': 'OK'})

if __name__ == '__main__':
    print("\n" + "="*50)
    print("СИСТЕМА ОБУЧЕНИЯ")
    print("="*50)
    print("\nhttp://localhost:5000")
    print("admin / admin")
    print("="*50 + "\n")
    app.run(host='127.0.0.1', port=5000, debug=False)