# app.py - Versi yang diperbaiki
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import sqlite3
import random
import string
from datetime import datetime, timezone, timedelta
import os
import secrets
import hashlib
from contextlib import contextmanager

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(16))

# Timezone Indonesia (WIB)
WIB = timezone(timedelta(hours=7))

def get_current_time():
    """Get current time in WIB timezone"""
    return datetime.now(WIB)

def format_datetime(dt_string, format_type='full'):
    """Format datetime string to Indonesian format"""
    try:
        if not dt_string:
            return '-'
        
        # Parse datetime string
        if isinstance(dt_string, str):
            # Handle different datetime formats
            try:
                # Try parsing ISO format first
                dt = datetime.fromisoformat(dt_string.replace('Z', '+00:00'))
            except ValueError:
                try:
                    # Try parsing standard format
                    dt = datetime.strptime(dt_string, '%Y-%m-%d %H:%M:%S')
                    dt = dt.replace(tzinfo=timezone.utc)
                except ValueError:
                    # If all fails, return as is
                    return dt_string
        else:
            dt = dt_string
        
        # Convert to WIB if needed
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        dt_wib = dt.astimezone(WIB)
        
        if format_type == 'date':
            return dt_wib.strftime('%d-%m-%Y')
        elif format_type == 'time':
            return dt_wib.strftime('%H:%M')
        elif format_type == 'datetime':
            return dt_wib.strftime('%d-%m-%Y %H:%M')
        else:  # full
            return dt_wib.strftime('%d-%m-%Y %H:%M:%S')
            
    except Exception as e:
        print(f"Error formatting datetime: {e}")
        return dt_string if dt_string else '-'

@contextmanager
def get_db_connection():
    """Context manager untuk database connection"""
    conn = sqlite3.connect('quiz.db')
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def hash_password(password):
    """Hash password menggunakan SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    """Inisialisasi database dan tabel"""
    print("📄 Inisialisasi database...")
    try:
        with get_db_connection() as conn:
            c = conn.cursor()
            
            # Table untuk quiz dengan password
            c.execute('''CREATE TABLE IF NOT EXISTS quizzes
                         (id INTEGER PRIMARY KEY AUTOINCREMENT,
                          code TEXT UNIQUE NOT NULL,
                          title TEXT NOT NULL,
                          creator TEXT NOT NULL,
                          password_hash TEXT NOT NULL,
                          created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
            
            # Table untuk soal
            c.execute('''CREATE TABLE IF NOT EXISTS questions
                         (id INTEGER PRIMARY KEY AUTOINCREMENT,
                          quiz_code TEXT NOT NULL,
                          question TEXT NOT NULL,
                          option_a TEXT NOT NULL,
                          option_b TEXT NOT NULL,
                          option_c TEXT NOT NULL,
                          option_d TEXT NOT NULL,
                          correct_answer TEXT NOT NULL,
                          FOREIGN KEY (quiz_code) REFERENCES quizzes (code))''')
            
            # Table untuk hasil - dengan timezone WIB
            c.execute('''CREATE TABLE IF NOT EXISTS results
                         (id INTEGER PRIMARY KEY AUTOINCREMENT,
                          quiz_code TEXT NOT NULL,
                          participant_name TEXT NOT NULL,
                          score INTEGER NOT NULL,
                          total_questions INTEGER NOT NULL,
                          completed_at TIMESTAMP DEFAULT (datetime('now', 'localtime')),
                          FOREIGN KEY (quiz_code) REFERENCES quizzes (code))''')
            
            conn.commit()
            
        print("✅ Database dan tabel berhasil dibuat!")
        return True
    except Exception as e:
        print(f"❌ Error membuat database: {e}")
        return False

def check_and_create_db():
    """Check apakah database sudah ada, jika belum buat baru"""
    if not os.path.exists('quiz.db'):
        print("🔍 File database tidak ditemukan. Membuat database baru...")
        return init_db()
    else:
        try:
            with get_db_connection() as conn:
                c = conn.cursor()
                c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='quizzes'")
                result = c.fetchone()
                
                if not result:
                    print("📋 Tabel tidak ditemukan. Membuat tabel baru...")
                    return init_db()
                else:
                    # Check apakah kolom password_hash sudah ada
                    c.execute("PRAGMA table_info(quizzes)")
                    columns = [column[1] for column in c.fetchall()]
                    if 'password_hash' not in columns:
                        print("🔄 Menambahkan kolom password_hash...")
                        c.execute("ALTER TABLE quizzes ADD COLUMN password_hash TEXT DEFAULT ''")
                        conn.commit()
                    print("✅ Database sudah siap!")
                    return True
        except Exception as e:
            print(f"❌ Error checking database: {e}")
            return init_db()

# Inisialisasi database saat aplikasi dimulai
check_and_create_db()

def generate_quiz_code():
    """Generate kode quiz 6 digit acak"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

def validate_quiz_input(title, creator, password, confirm_password):
    """Validasi input quiz"""
    errors = []
    if not title or len(title.strip()) < 3:
        errors.append("Judul quiz minimal 3 karakter")
    if not creator or len(creator.strip()) < 2:
        errors.append("Nama pembuat minimal 2 karakter")
    if not password or len(password) < 4:
        errors.append("Password minimal 4 karakter")
    if password != confirm_password:
        errors.append("Password dan konfirmasi password tidak sama")
    return errors

def validate_question_input(question, options, correct_answer):
    """Validasi input soal"""
    errors = []
    if not question or len(question.strip()) < 5:
        errors.append("Pertanyaan minimal 5 karakter")
    
    for i, option in enumerate(options, 1):
        if not option or len(option.strip()) < 1:
            errors.append(f"Pilihan {chr(64+i)} tidak boleh kosong")
    
    if correct_answer not in ['A', 'B', 'C', 'D']:
        errors.append("Jawaban yang benar harus dipilih")
    
    return errors

# Template filter untuk datetime formatting
@app.template_filter('datetime_format')
def datetime_format_filter(value, format_type='full'):
    """Template filter untuk format datetime"""
    return format_datetime(value, format_type)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/create_quiz')
def create_quiz():
    return render_template('create_quiz.html')

@app.route('/submit_quiz', methods=['POST'])
def submit_quiz():
    try:
        title = request.form.get('title', '').strip()
        creator = request.form.get('creator', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validasi input
        errors = validate_quiz_input(title, creator, password, confirm_password)
        if errors:
            for error in errors:
                flash(error, 'error')
            return redirect(url_for('create_quiz'))
        
        # Generate unique code
        attempts = 0
        while attempts < 10:
            code = generate_quiz_code()
            with get_db_connection() as conn:
                c = conn.cursor()
                c.execute('SELECT code FROM quizzes WHERE code = ?', (code,))
                if not c.fetchone():
                    break
            attempts += 1
        
        if attempts >= 10:
            flash('Gagal generate kode unik. Coba lagi.', 'error')
            return redirect(url_for('create_quiz'))
        
        # Hash password dan insert quiz ke database
        password_hash = hash_password(password)
        current_time = get_current_time().strftime('%Y-%m-%d %H:%M:%S')
        
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute('INSERT INTO quizzes (code, title, creator, password_hash, created_at) VALUES (?, ?, ?, ?, ?)',
                      (code, title, creator, password_hash, current_time))
            conn.commit()
        
        flash(f'Quiz berhasil dibuat dengan kode: {code}. Silakan login untuk mengelola quiz Anda.', 'success')
        return redirect(url_for('login_quiz'))
        
    except Exception as e:
        flash(f'Error membuat quiz: {str(e)}', 'error')
        return redirect(url_for('create_quiz'))

@app.route('/login_quiz')
def login_quiz():
    return render_template('login_quiz.html')

@app.route('/verify_quiz_login', methods=['POST'])
def verify_quiz_login():
    try:
        quiz_code = request.form.get('quiz_code', '').upper().strip()
        password = request.form.get('password', '')
        
        if not quiz_code or not password:
            flash('Kode quiz dan password harus diisi!', 'error')
            return redirect(url_for('login_quiz'))
        
        # Check quiz dan password
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute('SELECT * FROM quizzes WHERE code = ?', (quiz_code,))
            quiz = c.fetchone()
            
            if not quiz:
                flash('Kode quiz tidak ditemukan!', 'error')
                return redirect(url_for('login_quiz'))
            
            # Verify password
            password_hash = hash_password(password)
            if quiz['password_hash'] != password_hash:
                flash('Password salah!', 'error')
                return redirect(url_for('login_quiz'))
        
        # Set session untuk creator
        session['quiz_code'] = quiz_code
        session['quiz_title'] = quiz['title']
        session['is_creator'] = True
        flash(f'Berhasil login ke quiz: {quiz["title"]}', 'success')
        return redirect(url_for('creator_dashboard'))
        
    except Exception as e:
        flash(f'Error login quiz: {str(e)}', 'error')
        return redirect(url_for('login_quiz'))

@app.route('/creator_dashboard')
def creator_dashboard():
    if not session.get('is_creator') or 'quiz_code' not in session:
        flash('Akses ditolak. Silakan login sebagai pembuat quiz.', 'error')
        return redirect(url_for('login_quiz'))
    
    try:
        quiz_code = session['quiz_code']
        
        with get_db_connection() as conn:
            c = conn.cursor()
            
            # Get quiz info
            c.execute('SELECT * FROM quizzes WHERE code = ?', (quiz_code,))
            quiz = c.fetchone()
            
            # Get questions count
            c.execute('SELECT COUNT(*) as count FROM questions WHERE quiz_code = ?', (quiz_code,))
            questions_count = c.fetchone()['count']
            
            # Get participants count
            c.execute('SELECT COUNT(*) as count FROM results WHERE quiz_code = ?', (quiz_code,))
            participants_count = c.fetchone()['count']
            
            # Get recent results (last 5)
            c.execute('''SELECT * FROM results 
                        WHERE quiz_code = ? 
                        ORDER BY completed_at DESC 
                        LIMIT 5''', (quiz_code,))
            recent_results = c.fetchall()
        
        return render_template('creator_dashboard.html', 
                             quiz=quiz,
                             questions_count=questions_count,
                             participants_count=participants_count,
                             recent_results=recent_results)
                             
    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'error')
        return redirect(url_for('home'))

@app.route('/add_questions')
def add_questions():
    if not session.get('is_creator') or 'quiz_code' not in session:
        flash('Akses ditolak. Silakan login sebagai pembuat quiz.', 'error')
        return redirect(url_for('login_quiz'))
    
    try:
        # Get existing questions
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute('SELECT * FROM questions WHERE quiz_code = ? ORDER BY id', (session['quiz_code'],))
            questions = c.fetchall()
        
        return render_template('add_questions.html', 
                             quiz_code=session['quiz_code'],
                             quiz_title=session['quiz_title'],
                             questions=questions)
    except Exception as e:
        flash(f'Error loading questions: {str(e)}', 'error')
        return redirect(url_for('creator_dashboard'))

@app.route('/save_question', methods=['POST'])
def save_question():
    if not session.get('is_creator') or 'quiz_code' not in session:
        flash('Akses ditolak. Silakan login sebagai pembuat quiz.', 'error')
        return redirect(url_for('login_quiz'))
    
    try:
        question = request.form.get('question', '').strip()
        option_a = request.form.get('option_a', '').strip()
        option_b = request.form.get('option_b', '').strip()
        option_c = request.form.get('option_c', '').strip()
        option_d = request.form.get('option_d', '').strip()
        correct_answer = request.form.get('correct_answer', '')
        edit_question_id = request.form.get('edit_question_id', '')
        
        # Validasi input
        options = [option_a, option_b, option_c, option_d]
        errors = validate_question_input(question, options, correct_answer)
        if errors:
            for error in errors:
                flash(error, 'error')
            return redirect(url_for('add_questions'))
        
        with get_db_connection() as conn:
            c = conn.cursor()
            
            if edit_question_id:  # Update existing question
                c.execute('''UPDATE questions 
                             SET question=?, option_a=?, option_b=?, option_c=?, option_d=?, correct_answer=?
                             WHERE id=? AND quiz_code=?''',
                          (question, option_a, option_b, option_c, option_d, correct_answer, 
                           edit_question_id, session['quiz_code']))
                flash('Soal berhasil diupdate!', 'success')
            else:  # Insert new question
                c.execute('''INSERT INTO questions 
                             (quiz_code, question, option_a, option_b, option_c, option_d, correct_answer)
                             VALUES (?, ?, ?, ?, ?, ?, ?)''',
                          (session['quiz_code'], question, option_a, option_b, option_c, option_d, correct_answer))
                flash('Soal berhasil ditambahkan!', 'success')
            
            conn.commit()
        
        return redirect(url_for('add_questions'))
        
    except Exception as e:
        flash(f'Error saving question: {str(e)}', 'error')
        return redirect(url_for('add_questions'))

@app.route('/delete_question/<int:question_id>', methods=['POST'])
def delete_question(question_id):
    if not session.get('is_creator') or 'quiz_code' not in session:
        flash('Akses ditolak. Silakan login sebagai pembuat quiz.', 'error')
        return redirect(url_for('login_quiz'))
    
    try:
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute('DELETE FROM questions WHERE id = ? AND quiz_code = ?', 
                     (question_id, session['quiz_code']))
            conn.commit()
            
            if c.rowcount > 0:
                flash('Soal berhasil dihapus!', 'success')
            else:
                flash('Soal tidak ditemukan!', 'error')
                
    except Exception as e:
        flash(f'Error deleting question: {str(e)}', 'error')
    
    return redirect(url_for('add_questions'))

@app.route('/view_results')
def view_results():
    if not session.get('is_creator') or 'quiz_code' not in session:
        flash('Akses ditolak. Silakan login sebagai pembuat quiz.', 'error')
        return redirect(url_for('login_quiz'))
    
    try:
        quiz_code = session['quiz_code']
        
        with get_db_connection() as conn:
            c = conn.cursor()
            
            # Get quiz info
            c.execute('SELECT * FROM quizzes WHERE code = ?', (quiz_code,))
            quiz = c.fetchone()
            
            if not quiz:
                flash('Quiz tidak ditemukan!', 'error')
                return redirect(url_for('home'))
            
            # Get results sorted by score DESC, then by completion time ASC
            c.execute('''SELECT r.*, q.title as quiz_title 
                        FROM results r 
                        JOIN quizzes q ON r.quiz_code = q.code
                        WHERE r.quiz_code = ? 
                        ORDER BY r.score DESC, r.completed_at ASC''', (quiz_code,))
            results = c.fetchall()
        
        return render_template('view_results.html', 
                             quiz=quiz, 
                             results=results)
        
    except Exception as e:
        print(f"Error in view_results: {e}")
        flash(f'Error loading results: {str(e)}', 'error')
        return redirect(url_for('creator_dashboard'))

@app.route('/creator_logout')
def creator_logout():
    session.pop('quiz_code', None)
    session.pop('quiz_title', None)
    session.pop('is_creator', None)
    flash('Anda telah logout dari dashboard creator.', 'success')
    return redirect(url_for('home'))

# === ROUTES UNTUK PESERTA QUIZ ===

@app.route('/join_quiz')
def join_quiz():
    return render_template('join_quiz.html')

@app.route('/start_quiz', methods=['POST'])
def start_quiz():
    try:
        quiz_code = request.form.get('quiz_code', '').upper().strip()
        participant_name = request.form.get('participant_name', '').strip()
        
        if not quiz_code or not participant_name:
            flash('Kode quiz dan nama harus diisi!', 'error')
            return redirect(url_for('join_quiz'))
        
        if len(participant_name) < 2:
            flash('Nama minimal 2 karakter!', 'error')
            return redirect(url_for('join_quiz'))
        
        # Check if quiz exists
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute('SELECT * FROM quizzes WHERE code = ?', (quiz_code,))
            quiz = c.fetchone()
            
            if not quiz:
                flash('Kode quiz tidak ditemukan!', 'error')
                return redirect(url_for('join_quiz'))
            
            # Get questions
            c.execute('SELECT * FROM questions WHERE quiz_code = ? ORDER BY id', (quiz_code,))
            questions = c.fetchall()
        
        if not questions:
            flash('Quiz belum memiliki soal!', 'error')
            return redirect(url_for('join_quiz'))
        
        # Clear any creator session
        session.pop('is_creator', None)
        
        session['current_quiz'] = quiz_code
        session['participant_name'] = participant_name
        session['quiz_title'] = quiz['title']
        session['current_question'] = 0
        session['answers'] = {}
        session['start_time'] = get_current_time().isoformat()
        
        return redirect(url_for('take_quiz'))
        
    except Exception as e:
        flash(f'Error joining quiz: {str(e)}', 'error')
        return redirect(url_for('join_quiz'))

@app.route('/take_quiz')
def take_quiz():
    if 'current_quiz' not in session or session.get('is_creator'):
        flash('Session expired. Silakan join quiz lagi.', 'error')
        return redirect(url_for('home'))
    
    try:
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute('SELECT * FROM questions WHERE quiz_code = ? ORDER BY id', (session['current_quiz'],))
            questions = c.fetchall()
        
        current_q = session['current_question']
        
        if current_q >= len(questions):
            return redirect(url_for('submit_answers'))
        
        question = questions[current_q]
        
        return render_template('take_quiz.html', 
                             question=question,
                             question_number=current_q + 1,
                             total_questions=len(questions),
                             quiz_title=session['quiz_title'])
                             
    except Exception as e:
        flash(f'Error loading quiz: {str(e)}', 'error')
        return redirect(url_for('home'))

@app.route('/next_question', methods=['POST'])
def next_question():
    if 'current_quiz' not in session or session.get('is_creator'):
        flash('Session expired. Silakan join quiz lagi.', 'error')
        return redirect(url_for('home'))
    
    try:
        current_q = session['current_question']
        answer = request.form.get('answer')
        
        if answer:
            session['answers'][str(current_q)] = answer
            session.modified = True
        
        session['current_question'] = current_q + 1
        return redirect(url_for('take_quiz'))
        
    except Exception as e:
        flash(f'Error saving answer: {str(e)}', 'error')
        return redirect(url_for('take_quiz'))

@app.route('/submit_answers')
def submit_answers():
    if 'current_quiz' not in session or session.get('is_creator'):
        flash('Session expired. Silakan join quiz lagi.', 'error')
        return redirect(url_for('home'))
    
    try:
        quiz_code = session['current_quiz']
        participant_name = session['participant_name']
        answers = session.get('answers', {})
        
        # Get correct answers
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute('SELECT id, correct_answer FROM questions WHERE quiz_code = ? ORDER BY id', (quiz_code,))
            questions = c.fetchall()
            
            correct_answers = {str(i): row['correct_answer'] for i, row in enumerate(questions)}
            
            # Calculate score
            score = 0
            for q_num, user_answer in answers.items():
                if user_answer == correct_answers.get(q_num):
                    score += 1
            
            total_questions = len(correct_answers)
            
            # Save result dengan waktu WIB
            current_time = get_current_time().strftime('%Y-%m-%d %H:%M:%S')
            c.execute('INSERT INTO results (quiz_code, participant_name, score, total_questions, completed_at) VALUES (?, ?, ?, ?, ?)',
                      (quiz_code, participant_name, score, total_questions, current_time))
            conn.commit()
        
        # Clear participant session
        for key in ['current_quiz', 'participant_name', 'current_question', 'answers', 'quiz_title', 'start_time']:
            session.pop(key, None)
        
        return render_template('result.html', 
                             score=score, 
                             total=total_questions,
                             percentage=round((score/total_questions)*100, 1) if total_questions > 0 else 0)
                             
    except Exception as e:
        flash(f'Error submitting answers: {str(e)}', 'error')
        return redirect(url_for('home'))

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

if __name__ == '__main__':
    check_and_create_db()
    app.run(debug=True, host='0.0.0.0', port=5001)