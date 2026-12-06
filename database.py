import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm2manset.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # Servers table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS servers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        server_type TEXT NOT NULL,
        opening_date TEXT NOT NULL,
        website_url TEXT,
        discord_url TEXT,
        logo_url TEXT,
        banner_url TEXT,
        reward_pool TEXT,
        description TEXT,
        is_featured INTEGER DEFAULT 0,
        is_this_week INTEGER DEFAULT 1,
        status TEXT DEFAULT 'active',
        votes_count INTEGER DEFAULT 150,
        rating REAL DEFAULT 4.9,
        online_players TEXT DEFAULT '2.500+ Aktif',
        tags TEXT DEFAULT 'Simyasız, Kuşaksız, Offline Pazar, AI Koruma',
        video_trailer_url TEXT DEFAULT '',
        guild_count INTEGER DEFAULT 35,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Safe column additions if table already existed
    for col, col_type in [
        ('votes_count', 'INTEGER DEFAULT 150'),
        ('rating', 'REAL DEFAULT 4.9'),
        ('online_players', 'TEXT DEFAULT "2.500+ Aktif"'),
        ('tags', 'TEXT DEFAULT "Simyasız, Kuşaksız, Offline Pazar"'),
        ('video_trailer_url', 'TEXT DEFAULT ""'),
        ('guild_count', 'INTEGER DEFAULT 35')
    ]:
        try:
            cursor.execute(f"ALTER TABLE servers ADD COLUMN {col} {col_type}")
        except sqlite3.OperationalError:
            pass  # column already exists

    # Interviews table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS interviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        guest_name TEXT NOT NULL,
        guest_title TEXT,
        server_name TEXT,
        video_type TEXT DEFAULT 'youtube',
        video_url TEXT,
        cover_image TEXT,
        summary TEXT,
        content TEXT,
        views INTEGER DEFAULT 0,
        is_featured INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Banners table (Right, Left, Header, In-feed)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS banners (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        position TEXT NOT NULL,
        title TEXT,
        image_url TEXT NOT NULL,
        target_url TEXT NOT NULL,
        is_active INTEGER DEFAULT 1,
        order_num INTEGER DEFAULT 0,
        clicks INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # News table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS news (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        category TEXT,
        image_url TEXT,
        summary TEXT,
        content TEXT,
        is_published INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Settings table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )
    ''')

    conn.commit()

    # Re-seed if needed or update existing with rich data
    cursor.execute('SELECT COUNT(*) FROM servers')
    if cursor.fetchone()[0] == 0:
        seed_data(conn)
    else:
        update_seed_data(conn)

    conn.close()

def seed_data(conn):
    cursor = conn.cursor()
    now = datetime.now()

    d1 = (now + timedelta(days=2)).strftime('%Y-%m-%d 21:00')
    d2 = (now + timedelta(days=4)).strftime('%Y-%m-%d 20:00')
    d3 = (now + timedelta(days=5)).strftime('%Y-%m-%d 21:00')
    d4 = (now + timedelta(days=6)).strftime('%Y-%m-%d 21:30')
    d5 = (now + timedelta(days=10)).strftime('%Y-%m-%d 20:00')

    servers = [
        (
            'Ejder2 Global',
            '1-99 Oldschool',
            d1,
            'https://ejder2.com',
            'https://discord.gg/ejder2',
            'https://images.unsplash.com/photo-1579783900882-c0d3dad7b119?w=300&h=300&fit=crop',
            'https://images.unsplash.com/photo-1542751371-adc38448a05e?w=800&h=400&fit=crop',
            '500.000 TL Nakit Turnuva Ödülü',
            '2008 ruhunu yaşatan, dolunayın ve madalyonun değerli olduğu efsanevi 1-99 Emek sunucusu. Simyasız, lycansız, kemersiz, tamamen hilesiz ve eşit rekabet!',
            1, 1, 'active', 1420, 4.9, '4.500+ Beklenen',
            'Simyasız, Kuşaksız, Lycansız, Çevrimdışı Pazar, Gelişmiş Svside AI',
            'dQw4w9WgXcQ', 48
        ),
        (
            'Astra2 Prime',
            '1-105 Orta Emek',
            d2,
            'https://astra2.net',
            'https://discord.gg/astra2',
            'https://images.unsplash.com/photo-1563089145-599997674d42?w=300&h=300&fit=crop',
            'https://images.unsplash.com/photo-1511512578047-dfb367046420?w=800&h=400&fit=crop',
            '350.000 TL Lonca & Bireysel Turnuvası',
            'Akıcı oyun motoru, yeni nesil zindan takipçisi, otomatik saatlik etkinlikler ve kusursuz hasar dengesi ile Türkiye nin en iddialı 1-105 sunucusu.',
            1, 1, 'active', 980, 4.8, '3.200+ Beklenen',
            'Simyalı, Kuşaklı, Hızlı Biyolog, Zindan Geri Dönüş, Legal Satış',
            'L_LUpnjgPso', 34
        ),
        (
            'Hisar2 Evolution',
            '55-120 Farm',
            d3,
            'https://hisar2.org',
            'https://discord.gg/hisar2',
            'https://images.unsplash.com/photo-1550745165-9bc0b252726f?w=300&h=300&fit=crop',
            'https://images.unsplash.com/photo-1538481199705-c710c4e965fc?w=800&h=400&fit=crop',
            '250.000 TL EP ve Nakit Ödül',
            'Derece sistemi, patron radar takipçisi, anlık biyolog, yüzlerce özel kostüm ve farm severlerin vazgeçilmez zindan maratonu.',
            0, 1, 'active', 760, 4.7, '2.800+ Beklenen',
            'Zindan Haritası, Derece Sistemi, Otomatik Av, Evrimli Silahlar',
            '', 26
        ),
        (
            'KutalmışMt2',
            '1-99 Hard Emek',
            d4,
            'https://kutalmis2.com',
            'https://discord.gg/kutalmis2',
            'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=300&h=300&fit=crop',
            'https://images.unsplash.com/photo-1538481199705-c710c4e965fc?w=800&h=400&fit=crop',
            '150.000 TL Ödül Havuzu',
            'Kuşaksız, simyasız, kemersiz gerçek zorluk deneyimi. Ticaret camı, uzaktan biyolog ve global offline pazar sistemi entegre.',
            0, 1, 'active', 640, 4.6, '2.100+ Beklenen',
            'Hard Emek, Dolunay Düşürmeli, Nostalji, Ticaret Camı',
            '', 19
        ),
        (
            'Olympus2 Wslik',
            '98-99 Wslik & Vadi',
            d5,
            'https://olympus2.net',
            'https://discord.gg/olympus2',
            'https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=300&h=300&fit=crop',
            'https://images.unsplash.com/photo-1509198397868-475647b2a1e5?w=800&h=400&fit=crop',
            '100.000 TL Bireysel WS Turnuvası',
            'Efsunlar tek tıkla sabitlenir, farm yapmadan anında item dizip lonca savaşlarına ve 1v1 düellolara katılabilirsiniz.',
            0, 0, 'active', 520, 4.5, '1.900+ Beklenen',
            'Tek Tık Efsun, Kadim Efsun, Hazır Biyolog, Arenalar',
            '', 22
        )
    ]

    cursor.executemany('''
    INSERT INTO servers (name, server_type, opening_date, website_url, discord_url, logo_url, banner_url, reward_pool, description, is_featured, is_this_week, status, votes_count, rating, online_players, tags, video_trailer_url, guild_count)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', servers)

    interviews = [
        (
            'Ejder2 Kurucusu [TL] Alihan: "2026 nın En Temiz 1-99 Altyapısını Kurduk"',
            '[TL] Alihan',
            'Ejder2 Baş Geliştiricisi & Kurucusu',
            'Ejder2 Global',
            'youtube',
            'dQw4w9WgXcQ',
            'https://images.unsplash.com/photo-1511512578047-dfb367046420?w=800&h=450&fit=crop',
            'M2Manşet Özel Röportajı: Ejder2 nin 6 aylık geliştirme süreci, hile koruma sistemleri ve loncalara özel turnuva detaylarını konuştuk.',
            '''<h3>M2Manşet: Merhaba Alihan Bey, Ejder2 projesi nasıl ortaya çıktı?</h3>
<p><strong>[TL] Alihan:</strong> Merhabalar. Metin2 pazarında son yıllarda açılıp 2 hafta sonra kapanan sunuculardan oyuncular çok yoruldu. Biz 2012'den beri bu sektördeyiz. Amacımız nostaljik pvm hazzını modern bir altyapıyla birleştirmekti.</p>

<h3>M2Manşet: Sunucudaki hile koruması ve bot önlemleri nasıl olacak?</h3>
<p><strong>[TL] Alihan:</strong> Kendi geliştirdiğimiz AI destekli sunucu taraflı hareket doğrulama motorunu entegre ettik. Hilecilere ve oto av botlarına kesinlikle geçit verilmeyecek.</p>

<h3>M2Manşet: Büyük ödüllü turnuva hakkında bilgi verir misiniz?</h3>
<p><strong>[TL] Alihan:</strong> Açılışın 3. haftasında 500.000 TL nakit ödüllü resmi lonca turnuvamız start alacak. Tüm maçlar M2Manşet üzerinden canlı yayınlanacak.</p>''',
            1240,
            1
        ),
        (
            'Popüler Yayıncı Caner: "Yeni Metin2 Sezonunda Hangi Sunucular Öne Çıkıyor?"',
            'Caner "LordM2" Kaya',
            'Metin2 Yayıncısı & İçerik Üreticisi',
            'Genel Analiz',
            'youtube',
            'L_LUpnjgPso',
            'https://images.unsplash.com/photo-1542751371-adc38448a05e?w=800&h=450&fit=crop',
            'Yayıncı LordM2 ile haftanın açılacak sunucularını, pazarın nabzını ve oyuncuların beklentilerini değerlendirdik.',
            '''<h3>M2Manşet: Yayınlarınızda oyuncuların en çok aradığı şey ne?</h3>
<p><strong>Caner:</strong> Kesinlikle emeklerinin heba olmaması ve pazar dengesi. Oyuncu 1 hafta sabahlayıp kastığı itemin değerini korumasını istiyor.</p>
<h3>M2Manşet: Bu hafta hangi sunucularda yayın açacaksın?</h3>
<p><strong>Caner:</strong> Cuma akşamı Ejder2 açılışında 100 kişilik ekibimizle canlı yayında olacağız. Savaşları kaçırmayın!</p>''',
            890,
            1
        )
    ]

    cursor.executemany('''
    INSERT INTO interviews (title, guest_name, guest_title, server_name, video_type, video_url, cover_image, summary, content, views, is_featured)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', interviews)

    banners = [
        ('left_skyscraper', 'Ejder2 Büyük Açılış Sol Afişi', '/static/images/left_banner.png', 'https://ejder2.com', 1, 1, 245),
        ('right_skyscraper', 'Astra2 Prime Sağ Afişi', '/static/images/right_banner.png', 'https://astra2.net', 1, 1, 198),
        ('header_top', 'VIP Sponsor Sunucu Afişi', '/static/images/header_banner.png', 'https://ejder2.com', 1, 1, 512)
    ]

    cursor.executemany('''
    INSERT INTO banners (position, title, image_url, target_url, is_active, order_num, clicks)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', banners)

    news = [
        (
            'Aralık 2026 Metin2 Sunucu Takvimi Açıklandı',
            'Sunucu Haberleri',
            'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=800&h=400&fit=crop',
            'Bu ay Metin2 dünyasında rekor sayıda sunucu açılışı ve toplamda 1.5 Milyon TL turnuva ödülü dağıtılacak.',
            'Metin2 pazarında Aralık ayı fırtına gibi esiyor. Hem 1-99 hem de 1-105 tutkunları için bu ay 10 un üzerinde elit sunucu kapılarını açacak. Ayrıntılı takvimi sayfamızdan takip edebilirsiniz.',
            1
        ),
        (
            'Büyük Lonca Turnuvalarında Yeni Kurallar',
            'Turnuvalar',
            'https://images.unsplash.com/photo-1550745165-9bc0b252726f?w=800&h=400&fit=crop',
            'Lonca liderleri birliği turnuvalarda haksız rekabeti önlemek için yeni statü ve şaman kurallarını duyurdu.',
            'Savaşlarda grup dengesi ve şaman kritik/kutsama sınırlamaları oyuncuların ortak oylarıyla karara bağlandı.',
            1
        )
    ]

    cursor.executemany('''
    INSERT INTO news (title, category, image_url, summary, content, is_published)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', news)

    settings = [
        ('site_title', 'M2Manşet - Metin2 Haber, Sunucu Takvimi & Röportaj Portalı'),
        ('site_tagline', 'Türkiye nin En Güncel Metin2 Platformu'),
        ('announcement', '⚔️ Ejder2 Global 1-99 Emek bu Cuma 21:00 da Açılıyor! 500.000 TL Turnuva Ödüllü! Kayıtlar Başladı!'),
        ('discord_link', 'https://discord.gg/m2manset'),
        ('contact_email', 'reklam@m2manset.net'),
        ('admin_username', 'admin'),
        ('admin_password', 'admin123')
    ]

    cursor.executemany('INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)', settings)
    conn.commit()

def update_seed_data(conn):
    cursor = conn.cursor()
    cursor.execute("UPDATE servers SET votes_count = 1420, rating = 4.9, online_players = '4.500+ Beklenen', tags = 'Simyasız, Kuşaksız, Lycansız, Offline Pazar, AI Koruma', guild_count = 48 WHERE name LIKE '%Ejder2%'")
    cursor.execute("UPDATE servers SET votes_count = 980, rating = 4.8, online_players = '3.200+ Beklenen', tags = 'Simyalı, Kuşaklı, Hızlı Biyolog, Zindan Geri Dönüş, Legal Satış', guild_count = 34 WHERE name LIKE '%Astra2%'")
    cursor.execute("UPDATE servers SET votes_count = 760, rating = 4.7, online_players = '2.800+ Beklenen', tags = 'Zindan Haritası, Derece Sistemi, Otomatik Av, Evrimli Silahlar', guild_count = 26 WHERE name LIKE '%Hisar2%'")
    cursor.execute("UPDATE servers SET votes_count = 640, rating = 4.6, online_players = '2.100+ Beklenen', tags = 'Hard Emek, Dolunay Düşürmeli, Nostalji, Ticaret Camı', guild_count = 19 WHERE name LIKE '%Kutal%'")
    cursor.execute("UPDATE servers SET votes_count = 520, rating = 4.5, online_players = '1.900+ Beklenen', tags = 'Tek Tık Efsun, Kadim Efsun, Hazır Biyolog, Arenalar', guild_count = 22 WHERE name LIKE '%Olympus%'")
    conn.commit()

if __name__ == '__main__':
    init_db()
    print("M2Manşet veritabanı başarıyla güncellendi.")
