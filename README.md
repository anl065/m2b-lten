# ⚔️ M2Bülten - Metin2 Haber, Sunucu Takvimi & Röportaj Portalı

Türkiye'nin en kapsamlı, modern ve tam özellikli Metin2 portalı ve bülten yönetim sistemi.

---

## 🌟 Temel Özellikler

1. **Bu Hafta Açılacak Sunucular & Canlı Geri Sayım:**
   - Açılış tarihi ve saatine göre saniyelik canlı geri sayım sayacı.
   - 1-99 Oldschool, 1-105 Orta Emek, 55-120 Farm, 98-99 Wslik kategori filtreleri.
   - Ödül havuzu (Turnuva ödülü) ve sunucu özellikleri kartları.
   - VIP Sponsor sunucu öne çıkarma kurdelesi.

2. **Röportajlar & Video Yayını Bölümü:**
   - Sunucu kurucuları, baş geliştiriciler ve yayıncılarla yapılan özel röportajlar.
   - **Video Desteği:** YouTube video bağlantısı (ID) veya doğrudan panelden MP4 video dosyası yükleme.
   - Soru & Cevap biçimlendirilmiş detay sayfaları ve izlenme sayaçları.

3. **Reklam & Afiş Alanları (Sağ / Sol Kule ve Tepe Header):**
   - **Sol Kule Sabit Afiş (160x600 px):** Tüm sayfalarda kullanıcı kaydırdıkça sabit duran yüksek tıklama oranlı alan.
   - **Sağ Kule Sabit Afiş (160x600 px):** Sağ tarafta sabit sponsor afişi.
   - **Tepe Header VIP Afiş (970x120 px):** Anasayfa ve tüm sayfaların en üstünde yer alan sponsor afişi.
   - **Mobil Uyumlu:** Küçük ekranlarda ve mobilde otomatik olarak düzeni bozmadan sponsor şeridine dönüşür.
   - **Tıklama Takip Sistemi:** `/click/<banner_id>` üzerinden her afişin aldığı tıklama anlık olarak kaydedilir.

4. **Kapsamlı Yönetim Paneli (Admin Dashboard):**
   - **URL:** `http://127.0.0.1:5000/admin/login`
   - **Varsayılan Kullanıcı:** `admin`
   - **Varsayılan Şifre:** `admin123` (Panelden tek tıkla değiştirilebilir)
   - **Sunucu Yönetimi:** Yeni sunucu ekleme, düzenleme, silme, haftanın sunucusu yapma.
   - **Röportaj & Video Yönetimi:** Video yükleme / link ekleme, kapak görseli, soru-cevap metni yazma.
   - **Reklam & Afiş Yönetimi:** Sol/Sağ/Tepe afişleri için GIF veya PNG yükleme, hedef link belirleme, aktif/pasif yapma.
   - **Haber Yönetimi:** Pazar ve turnuva haberleri yayınlama.
   - **Site Ayarları:** Kayan duyuru bandı (ticker), site başlığı, Discord linki, iletişim e-postası ve admin şifresi değiştirme.

---

## 🌐 Domain (Alan Adı) ve %100 Ücretsiz Yayına Alma Rehberi

Kullanıcı talebinde belirtilen `m2bülten.net` konusu hakkında:

### 1. `.net` Uzantısı Hakkında Önemli Bilgi:
- Uluslararası kurallar gereği resmi `.net` alan adları ICANN tarafından yönetilir ve tamamen ücretsiz tescil edilemez (yıllık ortalama $10-12 civarındadır).
- İleride `m2bulten.net` veya `m2bülten.net` satın aldığınızda, aşağıdaki ücretsiz hosting servislerine **tek tıkla ve 0 TL ek ücretle** bağlayabilirsiniz.

### 2. %100 ÜCRETSİZ Yayına Alma Seçenekleri (Hemen Şimdi):

#### Seçenek A: Render.com (Önerilen - Ücretsiz Python/Flask Hosting)
1. Kodları GitHub hesabınıza yükleyin (`git push`).
2. [Render.com](https://render.com) üzerinde ücretsiz hesap açın.
3. **New Web Service** seçin ve GitHub deponuzu bağlayın.
4. Ayarlar:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python app.py`
5. Siteniz anında `https://m2bulten.onrender.com` olarak **ömür boyu ücretsiz** yayına açılır!

#### Seçenek B: PythonAnywhere (0 TL)
1. [PythonAnywhere.com](https://www.pythonanywhere.com)'da ücretsiz hesap oluşturun.
2. Web sekmesinden Flask projesi seçin ve dosyaları yükleyin.
3. Siteniz `https://m2bulten.pythonanywhere.com` olarak ücretsiz çalışır.

#### Seçenek C: Vercel / Railway
- Projeyi GitHub üzerinden Vercel veya Railway'e bağlayarak ücretsiz subdomain (`m2bulten.vercel.app`) ile hemen yayınlayabilirsiniz.

---

## 💻 Yerel Ortamda Çalıştırma

```bash
# Proje dizinine gidin
cd C:\Users\pc\.gemini\antigravity\scratch\m2bulten

# Gerekli kütüphaneleri yükleyin
pip install -r requirements.txt

# Veritabanını hazırlayın ve tohum verileri yükleyin
python database.py

# Sunucuyu başlatın
python app.py
```

Tarayıcınızda açın:
👉 **Web Sitesi:** [http://127.0.0.1:5000](http://127.0.0.1:5000)  
👉 **Yönetim Paneli:** [http://127.0.0.1:5000/admin/login](http://127.0.0.1:5000/admin/login)
