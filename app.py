import os
import sqlite3
import json
from datetime import datetime
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, url_for, session,
    flash, jsonify, send_from_directory
)
from werkzeug.utils import secure_filename
from database import get_db, init_db

app = Flask(__name__)
app.secret_key = 'm2manset_secret_key_metin2_gaming_2026'

# Ensure DB and tables are initialized on startup (essential for Gunicorn / Render)
init_db()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'mp4', 'webm'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            flash('Bu sayfayı görüntülemek için giriş yapmalısınız.', 'warning')
            return redirect(url_for('admin_login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def get_settings():
    db = get_db()
    rows = db.execute('SELECT key, value FROM settings').fetchall()
    return {row['key']: row['value'] for row in rows}

def get_active_banners():
    db = get_db()
    banners = db.execute('SELECT * FROM banners WHERE is_active = 1 ORDER BY order_num ASC, id DESC').fetchall()
    res = {
        'left_skyscraper': None,
        'right_skyscraper': None,
        'header_top': None,
        'in_feed': None
    }
    for b in banners:
        pos = b['position']
        if pos in res and res[pos] is None:
            res[pos] = b
    return res

@app.context_processor
def inject_global_data():
    settings = get_settings()
    banners = get_active_banners()
    db = get_db()
    
    upcoming_count = db.execute('SELECT COUNT(*) FROM servers WHERE is_this_week = 1 AND status = "active"').fetchone()[0]
    total_votes = db.execute('SELECT COALESCE(SUM(votes_count), 0) FROM servers').fetchone()[0]
    
    return dict(
        settings=settings,
        banners=banners,
        upcoming_count=upcoming_count,
        total_votes=total_votes,
        current_year=datetime.now().year
    )

# --- PUBLIC ROUTES ---

@app.route('/')
def index():
    db = get_db()
    
    this_week_servers = db.execute('''
        SELECT * FROM servers 
        WHERE is_this_week = 1 AND status = 'active'
        ORDER BY is_featured DESC, votes_count DESC, opening_date ASC
    ''').fetchall()
    
    featured_servers = db.execute('''
        SELECT * FROM servers 
        WHERE is_featured = 1 AND status = 'active'
        ORDER BY votes_count DESC
        LIMIT 4
    ''').fetchall()
    
    all_servers = db.execute('''
        SELECT * FROM servers 
        WHERE status = 'active'
        ORDER BY is_featured DESC, opening_date ASC
    ''').fetchall()
    
    interviews = db.execute('''
        SELECT * FROM interviews 
        ORDER BY is_featured DESC, id DESC 
        LIMIT 4
    ''').fetchall()
    
    news_items = db.execute('''
        SELECT * FROM news 
        WHERE is_published = 1 
        ORDER BY id DESC 
        LIMIT 3
    ''').fetchall()
    
    return render_template(
        'index.html',
        this_week_servers=this_week_servers,
        featured_servers=featured_servers,
        all_servers=all_servers,
        interviews=interviews,
        news_items=news_items
    )

@app.route('/servers')
def servers_list():
    filter_type = request.args.get('type', 'all')
    search_q = request.args.get('q', '').strip()
    db = get_db()
    
    query = 'SELECT * FROM servers WHERE status = "active"'
    params = []
    
    if search_q:
        query += ' AND (name LIKE ? OR description LIKE ? OR tags LIKE ?)'
        wildcard = f"%{search_q}%"
        params.extend([wildcard, wildcard, wildcard])
        
    if filter_type == 'this_week':
        query += ' AND is_this_week = 1'
    elif filter_type == '1-99':
        query += ' AND server_type LIKE "%1-99%"'
    elif filter_type == '1-105':
        query += ' AND server_type LIKE "%1-105%"'
    elif filter_type == '55-120':
        query += ' AND server_type LIKE "%55-120%"'
    elif filter_type == 'wslik':
        query += ' AND (server_type LIKE "%wslik%" OR server_type LIKE "%ws%")'
        
    query += ' ORDER BY is_featured DESC, votes_count DESC, opening_date ASC'
    
    servers = db.execute(query, params).fetchall()
    return render_template('servers.html', servers=servers, active_filter=filter_type, search_q=search_q)

@app.route('/server/<int:id>')
def server_detail(id):
    db = get_db()
    server = db.execute('SELECT * FROM servers WHERE id = ?', (id,)).fetchone()
    if not server:
        flash('Sunucu bulunamadı.', 'danger')
        return redirect(url_for('servers_list'))
    
    other_servers = db.execute('SELECT * FROM servers WHERE id != ? AND status = "active" ORDER BY votes_count DESC LIMIT 4', (id,)).fetchall()
    return render_template('server_detail.html', server=server, other_servers=other_servers)

@app.route('/interviews')
def interviews_list():
    db = get_db()
    interviews = db.execute('SELECT * FROM interviews ORDER BY id DESC').fetchall()
    return render_template('interviews.html', interviews=interviews)

@app.route('/interview/<int:id>')
def interview_detail(id):
    db = get_db()
    db.execute('UPDATE interviews SET views = views + 1 WHERE id = ?', (id,))
    db.commit()
    
    interview = db.execute('SELECT * FROM interviews WHERE id = ?', (id,)).fetchone()
    if not interview:
        flash('Röportaj bulunamadı.', 'danger')
        return redirect(url_for('interviews_list'))
        
    related = db.execute('SELECT * FROM interviews WHERE id != ? ORDER BY id DESC LIMIT 3', (id,)).fetchall()
    return render_template('interview_detail.html', interview=interview, related=related)

@app.route('/news')
def news_list():
    db = get_db()
    news = db.execute('SELECT * FROM news WHERE is_published = 1 ORDER BY id DESC').fetchall()
    return render_template('news.html', news=news)

@app.route('/news/<int:id>')
def news_detail(id):
    db = get_db()
    item = db.execute('SELECT * FROM news WHERE id = ?', (id,)).fetchone()
    if not item:
        flash('Haber bulunamadı.', 'danger')
        return redirect(url_for('news_list'))
    return render_template('news_detail.html', item=item)

@app.route('/reklam')
def advertising():
    return render_template('advertising.html')

@app.route('/submit-server', methods=['GET', 'POST'])
def submit_server():
    return redirect(url_for('advertising'))

@app.route('/click/<int:banner_id>')
def track_click(banner_id):
    db = get_db()
    banner = db.execute('SELECT * FROM banners WHERE id = ?', (banner_id,)).fetchone()
    if banner:
        db.execute('UPDATE banners SET clicks = clicks + 1 WHERE id = ?', (banner_id,))
        db.commit()
        return redirect(banner['target_url'] or '/')
    return redirect(url_for('index'))

# --- INTERACTIVE API ENDPOINTS ---

@app.route('/api/vote/<int:server_id>', methods=['POST'])
def vote_server(server_id):
    voted_key = f'voted_server_{server_id}'
    if session.get(voted_key):
        return jsonify({'success': False, 'message': 'Bu sunucu için zaten oy kullandınız!'})
        
    db = get_db()
    db.execute('UPDATE servers SET votes_count = votes_count + 1 WHERE id = ?', (server_id,))
    db.commit()
    
    server = db.execute('SELECT votes_count FROM servers WHERE id = ?', (server_id,)).fetchone()
    session[voted_key] = True
    
    return jsonify({
        'success': True,
        'votes_count': server['votes_count'] if server else 0,
        'message': '🔥 Oyunuz ve desteğiniz kaydedildi!'
    })

# --- ADMIN ROUTES ---

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if session.get('logged_in'):
        return redirect(url_for('admin_dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        settings = get_settings()
        
        if username == settings.get('admin_username', 'admin') and password == settings.get('admin_password', 'admin123'):
            session['logged_in'] = True
            session['username'] = username
            flash('Yönetim paneline hoş geldiniz!', 'success')
            next_url = request.args.get('next')
            return redirect(next_url or url_for('admin_dashboard'))
        else:
            flash('Kullanıcı adı veya şifre hatalı!', 'danger')
            
    return render_template('admin/login.html')

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    flash('Başarıyla çıkış yaptınız.', 'info')
    return redirect(url_for('admin_login'))

@app.route('/admin')
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    db = get_db()
    stats = {
        'total_servers': db.execute('SELECT COUNT(*) FROM servers').fetchone()[0],
        'this_week_servers': db.execute('SELECT COUNT(*) FROM servers WHERE is_this_week = 1').fetchone()[0],
        'total_interviews': db.execute('SELECT COUNT(*) FROM interviews').fetchone()[0],
        'total_banners': db.execute('SELECT COUNT(*) FROM banners WHERE is_active = 1').fetchone()[0],
        'total_clicks': db.execute('SELECT COALESCE(SUM(clicks), 0) FROM banners').fetchone()[0],
        'total_views': db.execute('SELECT COALESCE(SUM(views), 0) FROM interviews').fetchone()[0],
        'total_votes': db.execute('SELECT COALESCE(SUM(votes_count), 0) FROM servers').fetchone()[0]
    }
    
    # Server type distribution for doughnut chart
    type_rows = db.execute('''
        SELECT server_type, COUNT(*) as cnt 
        FROM servers 
        GROUP BY server_type
    ''').fetchall()
    chart_types = {row['server_type']: row['cnt'] for row in type_rows}
    
    # Banner clicks distribution for bar chart
    banner_rows = db.execute('''
        SELECT title, clicks, position 
        FROM banners 
        ORDER BY clicks DESC 
        LIMIT 5
    ''').fetchall()
    chart_banners = [{'title': r['title'] or r['position'], 'clicks': r['clicks']} for r in banner_rows]
    
    recent_servers = db.execute('SELECT * FROM servers ORDER BY id DESC LIMIT 5').fetchall()
    recent_interviews = db.execute('SELECT * FROM interviews ORDER BY id DESC LIMIT 5').fetchall()
    banners = db.execute('SELECT * FROM banners ORDER BY id DESC').fetchall()
    
    return render_template(
        'admin/dashboard.html',
        stats=stats,
        chart_types=json.dumps(chart_types),
        chart_banners=json.dumps(chart_banners),
        recent_servers=recent_servers,
        recent_interviews=recent_interviews,
        banners=banners
    )

# --- Admin Server Management ---

@app.route('/admin/servers')
@login_required
def admin_servers():
    db = get_db()
    servers = db.execute('SELECT * FROM servers ORDER BY is_featured DESC, id DESC').fetchall()
    return render_template('admin/servers.html', servers=servers)

@app.route('/admin/servers/add', methods=['GET', 'POST'])
@login_required
def admin_servers_add():
    if request.method == 'POST':
        name = request.form.get('name')
        server_type = request.form.get('server_type')
        opening_date = request.form.get('opening_date')
        website_url = request.form.get('website_url')
        discord_url = request.form.get('discord_url')
        reward_pool = request.form.get('reward_pool')
        description = request.form.get('description')
        tags = request.form.get('tags', 'Simyasız, Kuşaksız, Offline Pazar')
        online_players = request.form.get('online_players', '2.500+ Beklenen')
        video_trailer_url = request.form.get('video_trailer_url', '')
        votes_count = int(request.form.get('votes_count', 150))
        is_featured = 1 if request.form.get('is_featured') else 0
        is_this_week = 1 if request.form.get('is_this_week') else 0
        status = request.form.get('status', 'active')
        
        logo_url = request.form.get('logo_url') or 'https://images.unsplash.com/photo-1542751371-adc38448a05e?w=300&h=300&fit=crop'
        if 'logo_file' in request.files:
            file = request.files['logo_file']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"logo_{int(datetime.now().timestamp())}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                logo_url = f"/static/uploads/{filename}"
                
        banner_url = request.form.get('banner_url') or ''
        if 'banner_file' in request.files:
            file = request.files['banner_file']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"srvban_{int(datetime.now().timestamp())}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                banner_url = f"/static/uploads/{filename}"

        db = get_db()
        db.execute('''
            INSERT INTO servers (name, server_type, opening_date, website_url, discord_url, logo_url, banner_url, reward_pool, description, tags, online_players, video_trailer_url, votes_count, is_featured, is_this_week, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, server_type, opening_date, website_url, discord_url, logo_url, banner_url, reward_pool, description, tags, online_players, video_trailer_url, votes_count, is_featured, is_this_week, status))
        db.commit()
        
        flash('Yeni sunucu başarıyla eklendi!', 'success')
        return redirect(url_for('admin_servers'))
        
    return render_template('admin/server_form.html', server=None)

@app.route('/admin/servers/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def admin_servers_edit(id):
    db = get_db()
    server = db.execute('SELECT * FROM servers WHERE id = ?', (id,)).fetchone()
    if not server:
        flash('Sunucu bulunamadı.', 'danger')
        return redirect(url_for('admin_servers'))
        
    if request.method == 'POST':
        name = request.form.get('name')
        server_type = request.form.get('server_type')
        opening_date = request.form.get('opening_date')
        website_url = request.form.get('website_url')
        discord_url = request.form.get('discord_url')
        reward_pool = request.form.get('reward_pool')
        description = request.form.get('description')
        tags = request.form.get('tags', server['tags'] or '')
        online_players = request.form.get('online_players', server['online_players'] or '')
        video_trailer_url = request.form.get('video_trailer_url', server['video_trailer_url'] or '')
        votes_count = int(request.form.get('votes_count', server['votes_count'] or 100))
        is_featured = 1 if request.form.get('is_featured') else 0
        is_this_week = 1 if request.form.get('is_this_week') else 0
        status = request.form.get('status', 'active')
        
        logo_url = request.form.get('logo_url') or server['logo_url']
        if 'logo_file' in request.files:
            file = request.files['logo_file']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"logo_{int(datetime.now().timestamp())}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                logo_url = f"/static/uploads/{filename}"
                
        banner_url = request.form.get('banner_url') or server['banner_url']
        if 'banner_file' in request.files:
            file = request.files['banner_file']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"srvban_{int(datetime.now().timestamp())}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                banner_url = f"/static/uploads/{filename}"
                
        db.execute('''
            UPDATE servers 
            SET name=?, server_type=?, opening_date=?, website_url=?, discord_url=?, logo_url=?, banner_url=?, reward_pool=?, description=?, tags=?, online_players=?, video_trailer_url=?, votes_count=?, is_featured=?, is_this_week=?, status=?
            WHERE id = ?
        ''', (name, server_type, opening_date, website_url, discord_url, logo_url, banner_url, reward_pool, description, tags, online_players, video_trailer_url, votes_count, is_featured, is_this_week, status, id))
        db.commit()
        
        flash('Sunucu bilgileri güncellendi.', 'success')
        return redirect(url_for('admin_servers'))
        
    return render_template('admin/server_form.html', server=server)

@app.route('/admin/servers/delete/<int:id>', methods=['POST'])
@login_required
def admin_servers_delete(id):
    db = get_db()
    db.execute('DELETE FROM servers WHERE id = ?', (id,))
    db.commit()
    flash('Sunucu silindi.', 'info')
    return redirect(url_for('admin_servers'))

# --- Admin Interview Management ---

@app.route('/admin/interviews')
@login_required
def admin_interviews():
    db = get_db()
    interviews = db.execute('SELECT * FROM interviews ORDER BY id DESC').fetchall()
    return render_template('admin/interviews.html', interviews=interviews)

@app.route('/admin/interviews/add', methods=['GET', 'POST'])
@login_required
def admin_interviews_add():
    if request.method == 'POST':
        title = request.form.get('title')
        guest_name = request.form.get('guest_name')
        guest_title = request.form.get('guest_title')
        server_name = request.form.get('server_name')
        video_type = request.form.get('video_type', 'youtube')
        video_url = request.form.get('video_url', '')
        summary = request.form.get('summary')
        content = request.form.get('content')
        is_featured = 1 if request.form.get('is_featured') else 0
        
        cover_image = request.form.get('cover_image') or 'https://images.unsplash.com/photo-1542751371-adc38448a05e?w=800&h=450&fit=crop'
        if 'cover_file' in request.files:
            file = request.files['cover_file']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"interview_cover_{int(datetime.now().timestamp())}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                cover_image = f"/static/uploads/{filename}"
                
        if video_type == 'upload' and 'video_file' in request.files:
            file = request.files['video_file']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"video_{int(datetime.now().timestamp())}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                video_url = f"/static/uploads/{filename}"

        db = get_db()
        db.execute('''
            INSERT INTO interviews (title, guest_name, guest_title, server_name, video_type, video_url, cover_image, summary, content, is_featured)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (title, guest_name, guest_title, server_name, video_type, video_url, cover_image, summary, content, is_featured))
        db.commit()
        
        flash('Röportaj başarıyla yayınlandı!', 'success')
        return redirect(url_for('admin_interviews'))
        
    return render_template('admin/interview_form.html', interview=None)

@app.route('/admin/interviews/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def admin_interviews_edit(id):
    db = get_db()
    interview = db.execute('SELECT * FROM interviews WHERE id = ?', (id,)).fetchone()
    if not interview:
        flash('Röportaj bulunamadı.', 'danger')
        return redirect(url_for('admin_interviews'))
        
    if request.method == 'POST':
        title = request.form.get('title')
        guest_name = request.form.get('guest_name')
        guest_title = request.form.get('guest_title')
        server_name = request.form.get('server_name')
        video_type = request.form.get('video_type', 'youtube')
        video_url = request.form.get('video_url', interview['video_url'])
        summary = request.form.get('summary')
        content = request.form.get('content')
        is_featured = 1 if request.form.get('is_featured') else 0
        
        cover_image = request.form.get('cover_image') or interview['cover_image']
        if 'cover_file' in request.files:
            file = request.files['cover_file']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"interview_cover_{int(datetime.now().timestamp())}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                cover_image = f"/static/uploads/{filename}"
                
        if video_type == 'upload' and 'video_file' in request.files:
            file = request.files['video_file']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"video_{int(datetime.now().timestamp())}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                video_url = f"/static/uploads/{filename}"
                
        db.execute('''
            UPDATE interviews 
            SET title=?, guest_name=?, guest_title=?, server_name=?, video_type=?, video_url=?, cover_image=?, summary=?, content=?, is_featured=?
            WHERE id = ?
        ''', (title, guest_name, guest_title, server_name, video_type, video_url, cover_image, summary, content, is_featured, id))
        db.commit()
        
        flash('Röportaj güncellendi.', 'success')
        return redirect(url_for('admin_interviews'))
        
    return render_template('admin/interview_form.html', interview=interview)

@app.route('/admin/interviews/delete/<int:id>', methods=['POST'])
@login_required
def admin_interviews_delete(id):
    db = get_db()
    db.execute('DELETE FROM interviews WHERE id = ?', (id,))
    db.commit()
    flash('Röportaj silindi.', 'info')
    return redirect(url_for('admin_interviews'))

# --- Admin Banner & Ad Management ---

@app.route('/admin/banners')
@login_required
def admin_banners():
    db = get_db()
    banners = db.execute('SELECT * FROM banners ORDER BY position, id DESC').fetchall()
    return render_template('admin/banners.html', banners=banners)

@app.route('/admin/banners/add', methods=['GET', 'POST'])
@login_required
def admin_banners_add():
    if request.method == 'POST':
        position = request.form.get('position')
        title = request.form.get('title')
        target_url = request.form.get('target_url')
        is_active = 1 if request.form.get('is_active') else 0
        order_num = int(request.form.get('order_num', 0))
        
        image_url = request.form.get('image_url') or ''
        if 'banner_file' in request.files:
            file = request.files['banner_file']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"banner_{position}_{int(datetime.now().timestamp())}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_url = f"/static/uploads/{filename}"
                
        if not image_url:
            flash('Lütfen bir afiş görseli yükleyin veya URL belirtin.', 'danger')
            return redirect(request.url)
            
        db = get_db()
        db.execute('''
            INSERT INTO banners (position, title, image_url, target_url, is_active, order_num)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (position, title, image_url, target_url, is_active, order_num))
        db.commit()
        
        flash('Reklam afişi başarıyla eklendi!', 'success')
        return redirect(url_for('admin_banners'))
        
    return render_template('admin/banner_form.html', banner=None)

@app.route('/admin/banners/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def admin_banners_edit(id):
    db = get_db()
    banner = db.execute('SELECT * FROM banners WHERE id = ?', (id,)).fetchone()
    if not banner:
        flash('Afiş bulunamadı.', 'danger')
        return redirect(url_for('admin_banners'))
        
    if request.method == 'POST':
        position = request.form.get('position')
        title = request.form.get('title')
        target_url = request.form.get('target_url')
        is_active = 1 if request.form.get('is_active') else 0
        order_num = int(request.form.get('order_num', 0))
        
        image_url = request.form.get('image_url') or banner['image_url']
        if 'banner_file' in request.files:
            file = request.files['banner_file']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"banner_{position}_{int(datetime.now().timestamp())}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_url = f"/static/uploads/{filename}"
                
        db.execute('''
            UPDATE banners 
            SET position=?, title=?, image_url=?, target_url=?, is_active=?, order_num=?
            WHERE id = ?
        ''', (position, title, image_url, target_url, is_active, order_num, id))
        db.commit()
        
        flash('Reklam afişi güncellendi.', 'success')
        return redirect(url_for('admin_banners'))
        
    return render_template('admin/banner_form.html', banner=banner)

@app.route('/admin/banners/delete/<int:id>', methods=['POST'])
@login_required
def admin_banners_delete(id):
    db = get_db()
    db.execute('DELETE FROM banners WHERE id = ?', (id,))
    db.commit()
    flash('Reklam afişi silindi.', 'info')
    return redirect(url_for('admin_banners'))

# --- Admin News Management ---

@app.route('/admin/news')
@login_required
def admin_news():
    db = get_db()
    news = db.execute('SELECT * FROM news ORDER BY id DESC').fetchall()
    return render_template('admin/news.html', news=news)

@app.route('/admin/news/add', methods=['GET', 'POST'])
@login_required
def admin_news_add():
    if request.method == 'POST':
        title = request.form.get('title')
        category = request.form.get('category')
        summary = request.form.get('summary')
        content = request.form.get('content')
        is_published = 1 if request.form.get('is_published') else 0
        
        image_url = request.form.get('image_url') or 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=800&h=400&fit=crop'
        if 'image_file' in request.files:
            file = request.files['image_file']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"news_{int(datetime.now().timestamp())}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_url = f"/static/uploads/{filename}"

        db = get_db()
        db.execute('''
            INSERT INTO news (title, category, image_url, summary, content, is_published)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, category, image_url, summary, content, is_published))
        db.commit()
        
        flash('Haber başarıyla yayınlandı!', 'success')
        return redirect(url_for('admin_news'))
        
    return render_template('admin/news_form.html', news=None)

@app.route('/admin/news/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def admin_news_edit(id):
    db = get_db()
    news_item = db.execute('SELECT * FROM news WHERE id = ?', (id,)).fetchone()
    if not news_item:
        flash('Haber bulunamadı.', 'danger')
        return redirect(url_for('admin_news'))
        
    if request.method == 'POST':
        title = request.form.get('title')
        category = request.form.get('category')
        summary = request.form.get('summary')
        content = request.form.get('content')
        is_published = 1 if request.form.get('is_published') else 0
        
        image_url = request.form.get('image_url') or news_item['image_url']
        if 'image_file' in request.files:
            file = request.files['image_file']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"news_{int(datetime.now().timestamp())}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_url = f"/static/uploads/{filename}"
                
        db.execute('''
            UPDATE news 
            SET title=?, category=?, image_url=?, summary=?, content=?, is_published=?
            WHERE id = ?
        ''', (title, category, image_url, summary, content, is_published, id))
        db.commit()
        
        flash('Haber güncellendi.', 'success')
        return redirect(url_for('admin_news'))
        
    return render_template('admin/news_form.html', news=news_item)

@app.route('/admin/news/delete/<int:id>', methods=['POST'])
@login_required
def admin_news_delete(id):
    db = get_db()
    db.execute('DELETE FROM news WHERE id = ?', (id,))
    db.commit()
    flash('Haber silindi.', 'info')
    return redirect(url_for('admin_news'))

# --- Admin Settings ---

@app.route('/admin/settings', methods=['GET', 'POST'])
@login_required
def admin_settings():
    db = get_db()
    if request.method == 'POST':
        keys = ['site_title', 'site_tagline', 'announcement', 'discord_link', 'contact_email', 'admin_username', 'admin_password']
        for k in keys:
            val = request.form.get(k)
            if val is not None and val != '':
                db.execute('INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)', (k, val))
        db.commit()
        flash('Site ve yönetim ayarları kaydedildi.', 'success')
        return redirect(url_for('admin_settings'))
        
    settings = get_settings()
    return render_template('admin/settings.html', settings=settings)

# --- Admin Broadcast Frame Studio ---

@app.route('/admin/studio', methods=['GET', 'POST'])
@login_required
def admin_studio():
    from studio_framer import build_framed_interview, build_transparent_obs_overlay
    generated_image = '/static/images/roportaj_manset_framed.png'
    obs_overlay = '/static/images/m2manset_obs_overlay_1920x1080.png'

    if request.method == 'POST':
        subtitle = request.form.get('subtitle', 'ÖZEL RÖPORTAJ  •  SEKTÖR ANALİZİ').strip()
        site_domain = request.form.get('site_domain', 'M2MANŞET.NET').strip()
        action = request.form.get('action', 'frame')

        if action == 'obs_overlay':
            out_name = f"obs_overlay_{int(datetime.now().timestamp())}.png"
            out_path = os.path.join(app.config['UPLOAD_FOLDER'], out_name)
            build_transparent_obs_overlay(out_path, subtitle=subtitle, site_domain=site_domain)
            obs_overlay = f"/static/uploads/{out_name}"
            flash('1920x1080 Şeffaf OBS Yayın Overlayi başarıyla oluşturuldu!', 'success')
        else:
            file = request.files.get('screenshot')
            if file and allowed_file(file.filename):
                src_name = secure_filename(f"studio_src_{int(datetime.now().timestamp())}_{file.filename}")
                src_path = os.path.join(app.config['UPLOAD_FOLDER'], src_name)
                file.save(src_path)

                out_name = f"studio_framed_{int(datetime.now().timestamp())}.png"
                out_path = os.path.join(app.config['UPLOAD_FOLDER'], out_name)
                build_framed_interview(src_path, out_path, subtitle=subtitle, site_domain=site_domain)
                generated_image = f"/static/uploads/{out_name}"
                flash('Görsel 1920x1080 Premium M2Manşet Çerçevesine alındı!', 'success')
            else:
                flash('Lütfen geçerli bir PNG/JPG görsel yükleyin.', 'danger')

    return render_template(
        'admin/studio.html',
        generated_image=generated_image,
        obs_overlay=obs_overlay
    )

if __name__ == '__main__':
    init_db()
    print("M2Manşet sunucusu http://127.0.0.1:5000 adresinde başlatılıyor...")
    app.run(host='0.0.0.0', port=5000, debug=True)
