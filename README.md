# ⚔️ M2Manşet - Metin2 AAA Haber, Sunucu Takvimi & Röportaj Portalı

Türkiye'nin en kapsamlı, modern ve tam özellikli Metin2 haber, sunucu takvimi ve manşet portalı.

---

## 🌟 Gelişmiş Özellikler

1. **Ateş Parçacıkları Motoru (Ember Canvas):**
   - Sayfa arka planında yükselen altın ve kırmızı köz/parçacık efektleri (Metin2 atmosferi).

2. **Canlı Dijital Geri Sayım & Online Durum Rozeti:**
   - Gün / Saat / Dakika / Saniye bazında dijital gösterge kartları.
   - Gerçek zamanlı sunucu durum rozeti (`🟢 4.500+ Beklenen Oyuncu` canlı nabız efekti).

3. **Topluluk Hype & Oylama Sistemi (AJAX):**
   - Ziyaretçiler anasayfadan veya detay sayfasından sunuculara anında **Hype / Oy** verebilir.
   - Sayfa yenilenmeden oy sayısı anlık güncellenir ve geri bildirim bildirimi (toast) çıkar.

4. **Anlık Arama & Çoklu Filtreleme Motoru:**
   - Arama kutusuna sunucu adı, yapı tipi (1-99, 1-105) veya özellik yazdığınız anda kartlar sayfa yenilenmeden filtrelenir.

5. **Sinema Modu (Theater Video Player Modal):**
   - Tanıtım fragmanları veya röportaj videoları karanlık sinema penceresinde sayfa terk edilmeden izlenir.

6. **Reklam & Afiş Yönetimi (Sağ / Sol Kule ve Tepe Header):**
   - **Sol Kule Sabit Afiş (160x600 px):** Sayfa kaydırıldıkça sabit kalan alan.
   - **Sağ Kule Sabit Afiş (160x600 px):** Sağ kenarda sabit sponsor kule alanı.
   - **Tepe Header VIP Afiş (970x120 px):** Büyük sponsorluk alanı.
   - Panelde anlık tıklama raporlaması.

7. **Yönetim Paneli & Chart.js Analitik Grafikleri:**
   - **Giriş:** `http://127.0.0.1:5000/admin/login` (admin / admin123)
   - 📊 **Sunucu Yapıları Dağılımı:** Hangi tür sunucuların yoğunlukta olduğunu gösteren halka grafik.
   - 📈 **Reklam Afişi Tıklama Performansı:** Hangi afişin ne kadar tıklandığını gösteren çubuk grafik.
   - Sunucu, Röportaj, Afiş ve Haber yönetimi.

---

## 🚀 Render.com Üzerinde %100 Ücretsiz Yayına Alma (Seçenek A)

Proje Render.com için özel olarak yapılandırılmıştır (`render.yaml`, `Procfile`, `requirements.txt` ve Git repo hazır).

### 3 Adımda Yayınlama:

1. **GitHub'da Depo Oluşturun:**
   - [GitHub.com](https://github.com/new) adresine gidip `m2manset` adında yeni bir boş repo açın.

2. **Kodları Gönderin:**
   - Proje klasöründeki `deploy_render.bat` dosyasını çift tıklatın ve GitHub linkinizi yapıştırın.
   *(Veya terminalden:)*
   ```bash
   cd C:\Users\pc\.gemini\antigravity\scratch\m2bulten
   git remote add origin https://github.com/KULLANICI_ADINIZ/m2manset.git
   git push -u origin main
   ```

3. **Render.com'da 1-Tıkla Başlatın:**
   - [dashboard.render.com](https://dashboard.render.com/select-repo?type=web) adresine gidin.
   - GitHub deponuzu seçin. `render.yaml` sayesinde tüm ayarlar otomatik dolacaktır.
   - **Apply / Create** butonuna basın.
   - Siteniz birkaç dakika içinde `https://m2manset.onrender.com` adresinde **ömür boyu ücretsiz** çalışmaya başlayacaktır!

---

## 💻 Yerel Ortamda Çalıştırma

```bash
cd C:\Users\pc\.gemini\antigravity\scratch\m2bulten
python app.py
```
👉 **Web Sitesi:** [http://127.0.0.1:5000](http://127.0.0.1:5000)  
👉 **Yönetim Paneli:** [http://127.0.0.1:5000/admin/login](http://127.0.0.1:5000/admin/login)
