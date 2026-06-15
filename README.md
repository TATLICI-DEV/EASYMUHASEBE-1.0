# 🧾 Akıllı Fatura Muhasebeleştirme Sistemi

> **Kocaeli Üniversitesi** · Siyasal Bilgiler Fakültesi · İktisat Bölümü  
> 2025–2026 Dönemi · İktisatta Bilgisayar Uygulamaları Dersi · Final Projesi

---

## 📌 Proje Tanımı

**Akıllı Fatura Muhasebeleştirme Sistemi**, muhasebe süreçlerini dijitalleştirmek ve otomatikleştirmek amacıyla geliştirilmiş bir web uygulamasıdır. Kullanıcılar PDF formatındaki faturalarını sisteme yükler; uygulama bu faturalar üzerinde yapay zeka destekli metin analizi (heuristik ve regex tabanlı) uygulayarak fatura tarihini, numarasını, firma adını, VKN/TCKN bilgisini, matrahı, KDV tutarını ve genel toplamı otomatik olarak çıkarır.

Çıkarılan veriler kullanıcı tarafından doğrulandıktan sonra tek tıkla muhasebeleştirilir; yevmiye fişleri hem **PDF** hem **Excel** formatında dışa aktarılabilir.

### 🎯 Hedef Kullanıcı Kitlesi

- Küçük ve orta ölçekli işletmelerin muhasebe sorumluları
- Muhasebe eğitimi alan öğrenciler
- Fatura yoğunluğunu azaltmak isteyen serbest muhasebeciler

---

## 🗂️ Proje Kapsamı

| Kapsam Dahili ✅ | Kapsam Dışı ❌ |
|---|---|
| PDF fatura yükleme ve veri çıkarımı | Resmi e-fatura entegrasyonu (GİB API) |
| Otomatik muhasebe hesabı önerisi | Çoklu kullanıcı / kimlik doğrulama sistemi |
| Toplu yevmiye fişi oluşturma (PDF + Excel) | Bulut tabanlı depolama |
| Geçmiş işlem görüntüleme ve silme | Mobil uygulama |
| Yapay zeka kurallarını özelleştirme | Gerçek zamanlı muhasebe yazılımı entegrasyonu |
| SQLite veritabanı ile veri saklama | |

---

## 👤 Kullanıcı Senaryoları ve Fonksiyonel Gereksinimler

### 1. Kullanıcı Girişi (Login)
- Uygulama açıldığında kullanıcıyı glassmorphism tasarımlı bir giriş ekranı karşılar.
- Kullanıcı adı ve şifre ile sisteme giriş yapılır.
- Giriş başarılı olduğunda backend tarafından bir oturum token’ı üretilir.
- Token, SessionStorage’da saklanır; sayfa yenilendiğinde tekrar giriş sorulmaz.
- Tüm API endpoint’leri token doğrulaması ile korunur (Bearer Token).
- Çıkış Yap butonu ile oturum sonlandırılır ve login ekranına dönülür.

### 2. Fatura Yükleme
- Kullanıcı, PDF faturasını sürükle-bırak yöntemiyle veya dosya seçerek yükler.
- Sistem, PDF içeriğini analiz ederek fatura verilerini otomatik doldurur.

### 3. Veri Doğrulama ve Düzenleme
- Kullanıcı, otomatik çıkarılan verileri (tarih, firma adı, matrah, KDV vb.) gözden geçirir.
- Yanlış veriler elle düzeltilebilir.
- Muhasebe hesapları (Gider, KDV, Satıcı) önerilir; kullanıcı onaylar veya değiştirir.

### 4. Muhasebeleştirme
- Kullanıcı Muhasebeleştir butonuna basar.
- Veri veritabanına kaydedilir.
- Birden fazla fatura seçilerek toplu işlem yapılabilir.

### 5. Rapor Çıktısı
- Seçili faturalar için **PDF yevmiye fişi** ve **Excel tablosu** oluşturulur.
- Oluşturulan dosyalar indirilebilir.

### 6. Yapay Zeka Kuralları
- Kullanıcı, firma-hesap eşleştirme kurallarını özelleştirebilir.
- Kurallar JSON tabanlı settings.json dosyasında saklanır.

---

## 🏗️ Sistem Mimarisi, Teknolojiler ve Araçlar

### Backend

| Teknoloji | Kullanım Amacı |
|---|---|
| **Python 3.x** | Ana programlama dili |
| **FastAPI** | REST API frameworku |
| **Uvicorn** | ASGI web sunucusu |
| **SQLAlchemy** | ORM veritabanı işlemleri |
| **SQLite** | Gömülü veritabanı (invoices.db) |
| **pdfplumber** | PDF metin çıkarımı |
| **ReportLab** | PDF rapor oluşturma |
| **openpyxl** | Excel rapor oluşturma |

### Frontend

| Teknoloji | Kullanım Amacı |
|---|---|
| **HTML5** | Sayfa yapısı |
| **CSS3** | Glassmorphism tabanlı modern UI |
| **Vanilla JavaScript** | API çağrıları ve dinamik arayüz |
| **Google Fonts (Inter)** | Tipografi |

### Yapay Zeka / Veri Çıkarım Katmanı

| Yöntem | Kullanım Amacı |
|---|---|
| **Regex** | Fatura no, VKN, tarih, tutar tespiti |
| **Heuristik Skorlama** | Firma adı ve tarih yakınsama analizi |
| **Matematiksel Hesaplama** | Eksik KDV/matrah değerlerinin türetilmesi |
| **Akıllı Hesap Atama** | Firma adına göre muhasebe hesabı önerisi |

---

## 🔄 İş Akışı (Workflow)

`
Kullanıcı PDF yükler
        │
        ▼
pdfplumber ile metin çıkarılır
        │
        ▼
Heuristik + Regex motoru veri alanlarını tespit eder
        │
        ▼
Eksik alanlar matematiksel olarak hesaplanır
        │
        ▼
Akıllı kural motoru muhasebe hesabını önerir (770, 191, 320)
        │
        ▼
Kullanıcı verileri doğrular / düzenler
        │
        ▼
Muhasebeleştir → SQLite veritabanına kaydedilir
        │
        ▼
Toplu seçimle PDF + Excel yevmiye fişi oluşturulur ✅
`

---

## 📁 Proje Dosya Yapısı

`
Muhasebe beta/
│
├── main.py              # FastAPI uygulama ve tüm API endpointleri
├── run.py               # Uygulama başlatıcı (browser + uvicorn)
├── models.py            # SQLAlchemy veritabanı modeli
├── database.py          # Veritabanı bağlantısı
├── pdf_parser.py        # PDF veri çıkarım motoru (AI/Heuristik)
├── pdf_generator.py     # Tekil PDF yevmiye fişi oluşturucu
├── report_generator.py  # Toplu PDF ve Excel rapor oluşturucu
├── requirements.txt     # Python bağımlılıkları
├── settings.json        # Yapay zeka firma-hesap kuralları
├── invoices.db          # SQLite veritabanı
│
├── static/
│   ├── index.html       # Ana web arayüzü
│   ├── style.css        # CSS stilleri
│   └── app.js           # Frontend JavaScript mantığı
│
├── uploads/             # Yüklenen PDF faturaları
├── outputs/             # Oluşturulan PDF/Excel raporları
└── dist/
    └── app.exe          # Derlenmiş standalone çalıştırılabilir
`

---

## 🚀 Kurulum ve Çalıştırma

### Gereksinimler
- Python 3.10 veya üzeri

### Adımlar

`ash
# 1. Bağımlılıkları yükle
pip install -r requirements.txt

# 2. Uygulamayı başlat
py run.py
`

Uygulama başladıktan sonra tarayıcı otomatik olarak http://localhost:8000 adresini açar.

> **Alternatif:** dist/ klasöründeki **app.exe** dosyasını çalıştırabilirsiniz. Python kurulumuna gerek yoktur.

---

## 🗄️ Veritabanı

SQLite tabanlı invoices.db dosyası kullanılmaktadır.

| Alan | Tür | Açıklama |
|---|---|---|
| id | INTEGER | Otomatik artan birincil anahtar |
| invoice_date | TEXT | Fatura tarihi |
| invoice_number | TEXT | Fatura numarası |
| vkn | TEXT | VKN / TCKN |
| company_name | TEXT | Firma adı |
| vat_rate | FLOAT | KDV oranı (%) |
| base_amount | FLOAT | Matrah |
| vat_amount | FLOAT | KDV tutarı |
| total_amount | FLOAT | Genel toplam |
| expense_account | TEXT | Gider hesabı (örn. 770) |
| vat_account | TEXT | KDV hesabı (örn. 191) |
| vendor_account | TEXT | Satıcı hesabı (örn. 320) |

---

## 🌐 API Endpointleri

| Method | URL | Açıklama |
|---|---|---|
| GET | / | Ana sayfa |
| POST | /api/login | Kullanıcı girişi (token döner) |
| POST | /api/logout | Oturumu sonlandır |
| GET | /api/auth-check | Oturum geçerliliğini kontrol et |
| POST | /api/upload | PDF yükle ve veri çıkar |
| POST | /api/save | Faturayı veritabanına kaydet |
| GET | /api/invoices | Tüm kayıtlı faturaları getir |
| DELETE | /api/invoices | Seçili faturaları sil |
| POST | /api/generate_batch | Toplu PDF + Excel rapor oluştur |
| GET | /api/download/{filename} | Rapor dosyasını indir |
| GET | /api/settings | Yapay zeka kurallarını getir |
| POST | /api/settings | Yapay zeka kurallarını güncelle |

---

## 📊 Uygulama Sekmeleri

| Sekme | Açıklama |
|---|---|
| 🚀 Yeni Fatura Yükle | PDF yükleme, otomatik veri çıkarımı, doğrulama ve muhasebeleştirme |
| 📊 Geçmiş İşlemler | Kayıtlı tüm faturalar, toplu seçim ve rapor üretimi |
| ⚙️ Yapay Zeka Kuralları | Firma-hesap eşleştirme kuralları yönetimi |

---

## 🔐 Kimlik Doğrulama ve Güvenlik

Uygulama, oturum tabanlı bir kimlik doğrulama sistemi içerir:

- Kullanıcı giriş bilgileri backend tarafında SHA-256 hash ile doğrulanır.
- Başarılı girişte rastgele üretilen 64 karakterlik bir token döner.
- Tüm API istekleri Authorization: Bearer header ile korunur.
- Yetkisiz erişim denemelerinde HTTP 401 hatası döner.
- Oturum bilgisi tarayıcının SessionStorage alanında tutulur (sekme kapanınca silinir).

**Varsayılan giriş bilgileri:**

| Alan | Değer |
|---|---|
| Kullanıcı Adı | admin |
| Şifre | admin123 |

---

## 📝 Lisans

Bu proje **Kocaeli Üniversitesi İktisatta Bilgisayar Uygulamaları** dersi kapsamında akademik amaçlarla geliştirilmiştir.
