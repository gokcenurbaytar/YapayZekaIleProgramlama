import os
import google.generativeai as genai

# 1. API Bağlantısı (Kendi Gemini API anahtarını buraya yaz)
API_KEY = "AQ.Ab8RN6LU8172BjUhlMw1hsrSxIkjT5MkN9s6Xcy92gXuoTKpSQ"
genai.configure(api_key=API_KEY)

# Not: Ödevde 'gemini-3.5-flash' yazıyor; hesapta hata verirse 'gemini-2.5-flash' yapabilirsin.
model = genai.GenerativeModel(model_name="gemini-3.5-flash")

# 2. Sistem Talimatları
sistem_mesaji = """
Sen uzman bir Frontend geliştiricisisin. Kullanıcının tasarım talebine göre birbirine bağlı 3 ayrı HTML5 sayfası üreteceksin.

KESİN KURALLAR:
1. Yanıtında açıklama, giriş veya kapanış metni YAZMA. Sadece aşağıdaki üç ayraç etiketini ve altlarında ilgili saf HTML kodlarını ver:
===INDEX.HTML===
===FORGOT_PASSWORD.HTML===
===SIGNUP.HTML===

2. Tasarım ve Teknik Kurallar:
- Tüm sayfalar modern, profesyonel, mobil uyumlu (responsive) ve karanlık mod (Dark Mode) olmalıdır.
- CSS ve JavaScript kodları harici dosya kullanmadan doğrudan her HTML dosyasının içinde (<style> ve <script>) yer almalıdır.
- Butonların üzerine gelindiğinde (hover) belirgin bir parlama (glow) animasyonu olmalıdır.
- Sayfalar arası geçiş bağlantıları (href) birebir dosya adlarıyla çalışmalıdır:
  * index.html -> forgot_password.html ve signup.html
  * forgot_password.html -> index.html
  * signup.html -> index.html
- JavaScript ile form doğrulama (boş alan kontrolü, geçerli e-posta formatı kontrolü, kayıt sayfasında şifre-şifre tekrar eşleşme kontrolü) eklenmelidir.
- Şifre alanlarında şifreyi göster/gizle (göz ikonu) özelliği çalışır durumda olmalıdır.

3. Sayfa Bileşenleri:
- index.html (Login): E-posta alanı, Şifre alanı (göster/gizle), Giriş Yap butonu, Şifremi Unuttum bağlantısı, Üye Ol bağlantısı.
- forgot_password.html (Forgot Password): Şifremi Unuttum başlığı, E-posta adresi alanı, Şifre Sıfırlama Bağlantısı Gönder butonu, Giriş sayfasına dön bağlantısı.
- signup.html (Sign Up): Ad Soyad alanı, E-posta alanı, Şifre alanı (göster/gizle), Şifre Tekrar alanı (göster/gizle), Üye Ol butonu, Giriş sayfasına dön bağlantısı.
"""

# 3. Kullanıcıdan Tasarım Talebi Alma
varsayilan_talep = (
    "Modern, profesyonel, karanlık temalı bir üyelik sistemi oluştur. "
    "Mor ve mavi neon renkler kullan. Login, Forgot Password ve Signup sayfaları "
    "aynı tasarım dilini kullansın. Sayfalar arasında geçişler çalışsın. "
    "Butonların üzerine gelindiğinde parlama efekti oluşsun."
)

print("Tasarım talebinizi yazın (Örnek talebi kullanmak için direkt Enter'a basın):")
tasarim_talebi = input("> ").strip() or varsayilan_talep

print("\nSayfalar yapay zekâ tarafından üretiliyor, lütfen bekleyin...")

response = model.generate_content(
    sistem_mesaji + "\n\nKullanıcı talebi:\n" + tasarim_talebi,
    generation_config={"temperature": 0.5, "max_output_tokens": 16000},
)

sonuc = response.text

# 4. Çıktı Ayrıştırma ve Dosyalara Kaydetme
dosyalar = [
    ("index.html", "===INDEX.HTML==="),
    ("forgot_password.html", "===FORGOT_PASSWORD.HTML==="),
    ("signup.html", "===SIGNUP.HTML==="),
]

for i, (dosya_adi, baslangic_etiketi) in enumerate(dosyalar):
    if baslangic_etiketi not in sonuc:
        print(f"Uyarı: {baslangic_etiketi} etiketi yanıtta bulunamadı!")
        continue

    baslangic_indeks = sonuc.index(baslangic_etiketi) + len(baslangic_etiketi)

    # Sonraki etiketin başlangıcını bul (son dosyaysa metnin sonuna kadar al)
    if i + 1 < len(dosyalar) and dosyalar[i + 1][1] in sonuc:
        bitis_indeks = sonuc.index(dosyalar[i + 1][1])
        html_kodu = sonuc[baslangic_indeks:bitis_indeks]
    else:
        html_kodu = sonuc[baslangic_indeks:]

    # Olası Markdown kod bloklarını temizle
    html_kodu = html_kodu.replace("```html", "").replace("```", "").strip()

    # UTF-8 ile kaydet
    with open(dosya_adi, "w", encoding="utf-8") as dosya:
        dosya.write(html_kodu)

    print(f"Oluşturuldu: {os.path.abspath(dosya_adi)}")

print("\nİşlem tamamlandı! index.html dosyasını tarayıcıda açıp test edebilirsin.")