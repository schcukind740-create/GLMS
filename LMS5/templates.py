"""
HTML шаблон интерфейса
"""

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Система обучения</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Arial, sans-serif; background: #0f0f1a; color: #e0e0e0; min-height: 100vh; }
        .header { background: linear-gradient(135deg, #2d1b69 0%, #1a0f3c 100%); color: white; padding: 25px; text-align: center; border-bottom: 1px solid #3d2b6e; }
        .container { max-width: 1200px; margin: 20px auto; padding: 0 20px; }
        .login-box, .register-box, .test-box { background: #1a1a2e; padding: 30px; border-radius: 15px; box-shadow: 0 5px 20px rgba(0,0,0,0.5); max-width: 500px; margin: 0 auto; border: 1px solid #2a2a4a; }
        input, select, button { width: 100%; padding: 12px; margin: 8px 0; border: 1px solid #3d3d60; border-radius: 8px; font-size: 14px; background: #0f0f1a; color: #e0e0e0; }
        button { background: linear-gradient(135deg, #6b4c9a 0%, #4a3570 100%); color: white; border: none; cursor: pointer; font-weight: bold; }
        button:hover { background: linear-gradient(135deg, #7b5caa 0%, #5a4580 100%); }
        button.danger { background: linear-gradient(135deg, #dc3545 0%, #a52834 100%); }
        button.success { background: linear-gradient(135deg, #28a745 0%, #1e7e34 100%); }
        button.warning { background: linear-gradient(135deg, #6b4c9a 0%, #6b4c9a 100%); color: #000; }
        button:disabled { opacity: 0.5; cursor: not-allowed; }
        .tabs { display: flex; gap: 10px; margin-bottom: 20px; }
        .tab { padding: 10px 20px; background: #252540; border-radius: 8px; cursor: pointer; text-align: center; }
        .tab.active { background: #6b4c9a; color: white; }
        .tests-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 20px; }
        .test-card { background: #1a1a2e; padding: 20px; border-radius: 12px; box-shadow: 0 3px 15px rgba(0,0,0,0.3); border: 1px solid #2a2a4a; }
        .test-card.completed { opacity: 0.7; border-color: #28a745; }
        .stats { display: flex; gap: 20px; margin-bottom: 30px; flex-wrap: wrap; }
        .stat-card { background: #1a1a2e; padding: 20px; border-radius: 12px; text-align: center; flex: 1; min-width: 150px; border: 1px solid #2a2a4a; }
        .stat-value { font-size: 36px; font-weight: bold; color: #9b7fd4; }
        .achievements-list { display: flex; gap: 15px; flex-wrap: wrap; }
        .achievement { background: #1a1a2e; padding: 15px; border-radius: 12px; text-align: center; min-width: 140px; border: 1px solid #2a2a4a; }
        .achievement.earned { background: #1e3a2e; border: 2px solid #28a745; }
        .achievement-icon { font-size: 32px; }
        table { width: 100%; background: #1a1a2e; border-collapse: collapse; margin: 20px 0; border-radius: 12px; overflow: hidden; }
        th, td { padding: 12px; border: 1px solid #2a2a4a; text-align: left; }
        th { background: #2d1b69; color: white; }
        .nav { display: flex; justify-content: space-between; align-items: center; padding: 15px 20px; background: #1a1a2e; margin-bottom: 20px; border-radius: 12px; border: 1px solid #2a2a4a; }
        .nav a { color: #9b7fd4; text-decoration: none; margin-left: 20px; cursor: pointer; }
        .error { color: #ff6b6b; padding: 10px; background: #3a1e2e; border-radius: 8px; margin: 10px 0; border-left: 4px solid #dc3545; }
        .success { color: #6bff8b; padding: 10px; background: #1e3a2e; border-radius: 8px; margin: 10px 0; border-left: 4px solid #28a745; }
        .progress-bar { width: 100%; height: 20px; background: #252540; border-radius: 10px; margin: 10px 0; overflow: hidden; }
        .progress-fill { height: 100%; background: linear-gradient(90deg, #6b4c9a 0%, #9b7fd4 100%); border-radius: 10px; width: 0%; }
        .badge { display: inline-block; padding: 4px 10px; background: #6b4c9a; border-radius: 20px; font-size: 12px; margin-left: 10px; }
        .btn-group { display: flex; gap: 10px; }
        .btn-group button { flex: 1; }
        a { color: #9b7fd4; text-decoration: none; }
    </style>
</head>
<body>
    <div id="app"><div id="content"></div></div>
    <script>
        let currentUser = null;
        let completedTests = [];
        let currentQuestions = [];
        let currentTest = null;
        let currentQIndex = 0;
        
        try { const saved = sessionStorage.getItem('user'); if (saved) currentUser = JSON.parse(saved); } catch(e) {}
        
        async function api(url, method = 'GET', data = null) {
            const options = { method, headers: {'Content-Type': 'application/json'} };
            if (data) options.body = JSON.stringify(data);
            return (await fetch(url, options)).json();
        }
        
        function logout() { sessionStorage.removeItem('user'); currentUser = null; showLogin(); }
        
        function showLogin() {
            document.getElementById('content').innerHTML = `
                <div class="header"><h1>Система обучения</h1></div>
                <div class="container">
                    <div class="login-box">
                        <h2 style="text-align:center;margin-bottom:20px;">Вход</h2>
                        <div class="tabs">
                            <div class="tab active" onclick="setRole('student')">Студент</div>
                            <div class="tab" onclick="setRole('teacher')">Преподаватель</div>
                            <div class="tab" onclick="setRole('admin')">Админ</div>
                        </div>
                        <input type="text" id="login" placeholder="Логин">
                        <input type="password" id="password" placeholder="Пароль">
                        <input type="hidden" id="role" value="student">
                        <div id="error" class="error" style="display:none;"></div>
                        <button onclick="doLogin()">Войти</button>
                        <p style="text-align:center;margin-top:15px;">
                            <a href="#" onclick="showRegister()">Регистрация</a> | 
                            <a href="#" onclick="showForgot()">Забыли пароль?</a>
                        </p>
                    </div>
                </div>
            `;
        }
        
        function setRole(role) {
            document.getElementById('role').value = role;
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            event.target.classList.add('active');
            document.getElementById('login').value = '';
            document.getElementById('password').value = '';
            if (role === 'admin') { document.getElementById('login').placeholder = 'admin'; document.getElementById('password').placeholder = 'admin'; }
            else { document.getElementById('login').placeholder = 'Логин'; document.getElementById('password').placeholder = 'Пароль'; }
        }
        
        async function doLogin() {
            const res = await api('/api/login', 'POST', {
                login: document.getElementById('login').value,
                password: document.getElementById('password').value,
                role: document.getElementById('role').value
            });
            if (res.error) { document.getElementById('error').style.display = 'block'; document.getElementById('error').textContent = res.error; return; }
            currentUser = res;
            sessionStorage.setItem('user', JSON.stringify(res));
            if (res.role === 'student') { 
                const p = await api('/api/student/' + res.id + '/progress');
                completedTests = p.completed_tests || [];
                showStudentDashboard(); 
            }
            else if (res.role === 'teacher') showTeacherPanel();
            else showAdminPanel();
        }
        
        function showRegister() {
            document.getElementById('content').innerHTML = `
                <div class="header"><h1>Регистрация</h1></div>
                <div class="container">
                    <div class="register-box">
                        <h2>Создать аккаунт</h2>
                        <select id="regRole" onchange="document.getElementById('codeDiv').style.display=this.value==='teacher'?'block':'none'">
                            <option value="student">Студент</option>
                            <option value="teacher">Преподаватель</option>
                        </select>
                        <input type="text" id="regName" placeholder="ФИО">
                        <input type="text" id="regLogin" placeholder="Логин">
                        <input type="email" id="regEmail" placeholder="Email (@gmail.com или @mail.ru)">
                        <input type="password" id="regPassword" placeholder="Пароль">
                        <div id="codeDiv" style="display:none;"><input type="text" id="teacherCode" placeholder="Код" value="TEACHER2024"></div>
                        <div id="regError" class="error" style="display:none;"></div>
                        <button onclick="doRegister()">Зарегистрироваться</button>
                        <p style="text-align:center;margin-top:15px;"><a href="#" onclick="showLogin()">Назад</a></p>
                    </div>
                </div>
            `;
        }
        
        async function doRegister() {
            const data = {
                name: document.getElementById('regName').value,
                login: document.getElementById('regLogin').value,
                email: document.getElementById('regEmail').value,
                password: document.getElementById('regPassword').value,
                role: document.getElementById('regRole').value
            };
            if (data.role === 'teacher' && document.getElementById('teacherCode').value !== 'TEACHER2024') {
                document.getElementById('regError').style.display = 'block';
                document.getElementById('regError').textContent = 'Неверный код';
                return;
            }
            const res = await api('/api/register', 'POST', data);
            if (res.error) { document.getElementById('regError').style.display = 'block'; document.getElementById('regError').textContent = res.error; return; }
            alert('Успешно!'); showLogin();
        }
        
        function showForgot() {
            document.getElementById('content').innerHTML = `
                <div class="header"><h1>Восстановление</h1></div>
                <div class="container"><div class="login-box">
                    <h3>Введите email</h3>
                    <input type="email" id="resetEmail" placeholder="Email">
                    <div id="resetMsg"></div>
                    <button onclick="sendReset()">Отправить код</button>
                    <div id="codeSec" style="display:none;margin-top:20px;">
                        <input type="text" id="resetCode" placeholder="Код (123456)">
                        <input type="password" id="newPass" placeholder="Новый пароль">
                        <button onclick="resetPass()">Сменить</button>
                    </div>
                    <p style="margin-top:15px;"><a href="#" onclick="showLogin()">Назад</a></p>
                </div></div>
            `;
        }
        
        async function sendReset() {
            const res = await api('/api/forgot-password', 'POST', {email: document.getElementById('resetEmail').value});
            if (res.error) { document.getElementById('resetMsg').innerHTML = '<div class="error">'+res.error+'</div>'; return; }
            document.getElementById('resetMsg').innerHTML = '<div class="success">Код: 123456</div>';
            document.getElementById('codeSec').style.display = 'block';
        }
        
        async function resetPass() {
            const res = await api('/api/reset-password', 'POST', {
                email: document.getElementById('resetEmail').value,
                code: document.getElementById('resetCode').value,
                new_password: document.getElementById('newPass').value
            });
            alert(res.error || 'Пароль изменен!');
            if (!res.error) showLogin();
        }
        
        async function showStudentDashboard() {
            const user = await api('/api/student/' + currentUser.id);
            const tests = await api('/api/tests');
            const ach = await api('/api/achievements/' + currentUser.id);
            const prog = user.points % 100;
            
            document.getElementById('content').innerHTML = `
                <div class="header"><h1>Панель студента</h1><p>${user.name}</p></div>
                <div class="nav">
                    <div></div>
                    <div>
                        <a onclick="showAchievements()">Достижения (${ach.filter(a=>a.earned).length})</a>
                        <a onclick="showLeaderboard()">Рейтинг</a>
                        <a onclick="showProfile()">Профиль</a>
                        <button class="danger" onclick="logout()">Выйти</button>
                    </div>
                </div>
                <div class="container">
                    <div class="stats">
                        <div class="stat-card"><div>Уровень</div><div class="stat-value">${user.level}</div></div>
                        <div class="stat-card"><div>Очки</div><div class="stat-value">${user.points}</div></div>
                        <div class="stat-card"><div>Пройдено</div><div class="stat-value">${completedTests.length}</div></div>
                    </div>
                    <div style="background:#1a1a2e;padding:20px;border-radius:12px;margin-bottom:30px;">
                        <div class="progress-bar"><div class="progress-fill" style="width:${prog}%"></div></div>
                        <p>${100 - prog} очков до уровня ${user.level + 1}</p>
                    </div>
                    <h3>Тесты</h3>
                    <div class="tests-grid">
                        ${tests.map(t => {
                            const comp = completedTests.includes(t.id);
                            return `<div class="test-card ${comp ? 'completed' : ''}">
                                <h4>${t.title} ${comp ? '<span class="badge">Пройден</span>' : ''}</h4>
                                <p>${t.description || ''}</p>
                                <p>Вопросов: ${t.questions?.length || 0}</p>
                                <p>Награда: ${t.points} очков/вопрос</p>
                                <button onclick="startTest(${t.id})" ${comp ? 'disabled' : ''}>${comp ? 'Пройден' : 'Начать'}</button>
                            </div>`;
                        }).join('')}
                    </div>
                </div>
            `;
        }
        
        async function startTest(id) {
            const test = await api('/api/tests/' + id + '/questions');
            const prog = await api('/api/tests/' + id + '/progress/' + currentUser.id);
            currentTest = test;
            currentQuestions = test.questions;
            currentQIndex = prog.answered_questions;
            if (currentQIndex >= currentQuestions.length) { alert('Тест пройден!'); showStudentDashboard(); return; }
            showQuestion();
        }
        
        function showQuestion() {
            const q = currentQuestions[currentQIndex];
            document.getElementById('content').innerHTML = `
                <div class="header"><h1>${currentTest.title}</h1></div>
                <div class="container"><div class="test-box">
                    <div style="margin-bottom:20px;">
                        <span>Вопрос ${currentQIndex + 1} из ${currentQuestions.length}</span>
                        <div class="progress-bar"><div class="progress-fill" style="width:${(currentQIndex/currentQuestions.length)*100}%"></div></div>
                    </div>
                    <h3>Вопрос:</h3>
                    <p style="font-size:18px;margin:20px 0;padding:20px;background:#0f0f1a;border-radius:8px;">${q.question}</p>
                    <input type="text" id="answer" placeholder="Ваш ответ" autofocus>
                    <div id="result"></div>
                    <div class="btn-group">
                        <button onclick="submitAnswer(${currentTest.id})">Ответить</button>
                        <button onclick="showStudentDashboard()" class="warning">Выйти</button>
                    </div>
                </div></div>
            `;
        }
        
        async function submitAnswer(testId) {
            const answer = document.getElementById('answer').value;
            const res = await api('/api/tests/' + testId + '/submit', 'POST', {
                answer, student_id: currentUser.id, question_index: currentQIndex
            });
            const r = document.getElementById('result');
            r.innerHTML = res.correct ? '<div class="success">Правильно! +'+res.points_earned+' очков!</div>' : '<div class="error">Неправильно!</div>';
            if (res.completed) { 
                r.innerHTML += '<div class="success">Тест завершен!</div>';
                completedTests.push(testId);
                setTimeout(() => showStudentDashboard(), 1500);
            } else {
                setTimeout(() => { currentQIndex++; showQuestion(); }, 1000);
            }
        }
        
        async function showAchievements() {
            const ach = await api('/api/achievements/' + currentUser.id);
            document.getElementById('content').innerHTML = `
                <div class="header"><h1>Достижения</h1></div>
                <div class="nav"><button onclick="showStudentDashboard()" class="warning">Назад</button><button onclick="logout()" class="danger">Выйти</button></div>
                <div class="container"><div class="achievements-list">
                    ${ach.map(a => `<div class="achievement ${a.earned ? 'earned' : ''}"><div class="achievement-icon">${a.icon}</div><h4>${a.name}</h4><p>${a.desc}</p><p><strong>+${a.reward}</strong></p><p style="color:${a.earned ? '#6bff8b' : '#ff6b6b'}">${a.earned ? 'Получено' : 'Не получено'}</p></div>`).join('')}
                </div></div>
            `;
        }
        
        async function showLeaderboard() {
            const lb = await api('/api/leaderboard');
            document.getElementById('content').innerHTML = `
                <div class="header"><h1>Рейтинг</h1></div>
                <div class="nav"><button onclick="showStudentDashboard()" class="warning">Назад</button></div>
                <div class="container"><table><tr><th>#</th><th>Имя</th><th>Уровень</th><th>Очки</th></tr>
                    ${lb.map((s,i) => `<tr><td>${i+1}</td><td>${s.name}</td><td>${s.level}</td><td>${s.points}</td></tr>`).join('')}
                </table></div>
            `;
        }
        
        async function showProfile() {
            const u = await api('/api/student/' + currentUser.id);
            document.getElementById('content').innerHTML = `
                <div class="header"><h1>Профиль</h1></div>
                <div class="nav"><button onclick="showStudentDashboard()" class="warning">Назад</button></div>
                <div class="container"><div class="login-box">
                    <input type="text" id="profName" value="${u.name}">
                    <input type="email" id="profEmail" value="${u.email}">
                    <input type="password" id="profPass" placeholder="Новый пароль">
                    <button onclick="updateProfile()" class="success">Сохранить</button>
                </div></div>
            `;
        }
        
        async function updateProfile() {
            await api('/api/student/' + currentUser.id, 'PUT', {
                name: document.getElementById('profName').value,
                email: document.getElementById('profEmail').value,
                password: document.getElementById('profPass').value || undefined
            });
            alert('Сохранено!'); showStudentDashboard();
        }
        
        async function showTeacherPanel() {
            const tests = await api('/api/tests');
            const users = await api('/api/admin/users');
            document.getElementById('content').innerHTML = `
                <div class="header"><h1>Преподаватель</h1></div>
                <div class="nav"><div></div><button onclick="logout()" class="danger">Выйти</button></div>
                <div class="container">
                    <div style="background:#1a1a2e;padding:20px;border-radius:12px;margin-bottom:20px;">
                        <h3>Создать тест</h3>
                        <input id="tTitle" placeholder="Название">
                        <textarea id="tQ" placeholder="Вопросы (вопрос=ответ, по одному на строку)" rows="4"></textarea>
                        <input id="tPoints" placeholder="Очки" value="10">
                        <button onclick="createTest()" class="success">Создать</button>
                    </div>
                    <h3>Тесты (${tests.length})</h3>
                    <div class="tests-grid">
                        ${tests.map(t => `<div class="test-card"><h4>${t.title}</h4><p>Вопросов: ${t.questions?.length||0}</p><div class="btn-group"><button onclick="deleteTest(${t.id})" class="danger">Удалить</button></div></div>`).join('')}
                    </div>
                    <h3>Студенты (${users.students?.length||0})</h3>
                    <table><tr><th>ID</th><th>Имя</th><th>Очки</th><th>Уровень</th></tr>
                        ${(users.students||[]).map(s => `<tr><td>${s.id}</td><td>${s.name}</td><td>${s.points}</td><td>${s.level}</td></tr>`).join('')}
                    </table>
                </div>
            `;
        }
        
        async function createTest() {
            const title = document.getElementById('tTitle').value;
            const points = parseInt(document.getElementById('tPoints').value);
            const lines = document.getElementById('tQ').value.split('\\n');
            const questions = lines.filter(l => l.includes('=')).map(l => {
                const [q, a] = l.split('=');
                return {question: q.trim(), answer: a.trim()};
            });
            await api('/api/admin/tests', 'POST', {title, questions, points_reward: points});
            alert('Создано!'); showTeacherPanel();
        }
        
        async function deleteTest(id) {
            if (confirm('Удалить?')) { await api('/api/admin/tests/' + id, 'DELETE'); showTeacherPanel(); }
        }
        
        async function showAdminPanel() {
            const users = await api('/api/admin/users');
            const tests = await api('/api/tests');
            document.getElementById('content').innerHTML = `
                <div class="header"><h1>Админ-панель</h1></div>
                <div class="nav"><div></div><button onclick="logout()" class="danger">Выйти</button></div>
                <div class="container">
                    <h3>Студенты (${users.students?.length||0})</h3>
                    <table><tr><th>ID</th><th>Логин</th><th>Имя</th><th>Очки</th><th>Действия</th></tr>
                        ${(users.students||[]).map(s => `<tr><td>${s.id}</td><td>${s.login}</td><td>${s.name}</td><td>${s.points}</td><td><button onclick="deleteUser(${s.id},'student')" class="danger">Удалить</button></td></tr>`).join('')}
                    </table>
                    <h3>Преподаватели</h3>
                    <table><tr><th>ID</th><th>Логин</th><th>Имя</th><th>Действия</th></tr>
                        ${(users.teachers||[]).map(t => `<tr><td>${t.id}</td><td>${t.login}</td><td>${t.name}</td><td><button onclick="deleteUser(${t.id},'teacher')" class="danger">Удалить</button></td></tr>`).join('')}
                    </table>
                    <h3>Тесты (${tests.length})</h3>
                    ${tests.map(t => `<div class="test-card"><h4>${t.title}</h4><button onclick="deleteTest(${t.id})" class="danger">Удалить</button></div>`).join('')}
                </div>
            `;
        }
        
        async function deleteUser(id, type) {
            if (confirm('Удалить?')) { await api('/api/admin/users/' + id + '?type=' + type, 'DELETE'); showAdminPanel(); }
        }
        
        if (currentUser) {
            if (currentUser.role === 'admin') showAdminPanel();
            else if (currentUser.role === 'teacher') showTeacherPanel();
            else { api('/api/student/' + currentUser.id + '/progress').then(p => { completedTests = p.completed_tests || []; showStudentDashboard(); }); }
        } else { showLogin(); }
    </script>
</body>
</html>
'''