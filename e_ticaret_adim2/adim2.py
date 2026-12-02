import os
import re
import google.generativeai as genai

# 1. API Bağlantısı (Teslimde kendi anahtarını gizlemeyi unutma)
API_KEY = "Api key"
genai.configure(api_key=API_KEY)

# Kotası boş olan model (gerekirse 'gemini-3.7-flash' veya 'gemini-3.8-flash' yap)
model = genai.GenerativeModel(model_name="gemini-3.5-flash-lite")

# 2. 1. Adım Sayfalarından Tasarım & Navbar Bağlamı
mevcut_baglam = ""
for dosya in ["index.html", "product.html", "contact.html"]:
    if os.path.exists(dosya):
        with open(dosya, "r", encoding="utf-8") as f:
            icerik = f.read()
        style_match = re.search(r"<style[^>]*>.*?</style>", icerik, flags=re.S | re.I)
        nav_match = re.search(r"<nav[^>]*>.*?</nav>", icerik, flags=re.S | re.I)
        header_match = re.search(r"<header[^>]*>.*?</header>", icerik, flags=re.S | re.I)
        footer_match = re.search(r"<footer[^>]*>.*?</footer>", icerik, flags=re.S | re.I)

        parcalar = [f"--- {dosya} ---"]
        if style_match:
            parcalar.append(style_match.group(0)[:2500])
        if nav_match:
            parcalar.append(nav_match.group(0))
        elif header_match:
            parcalar.append(header_match.group(0))
        if footer_match:
            parcalar.append(footer_match.group(0))
        mevcut_baglam += "\n".join(parcalar)
        break


import time


def akisli_uret(prompt, yedek_modeller=("gemini-3.7-flash", "gemini-2.5-flash")):
  aday_modeller = [model] + [
      genai.GenerativeModel(model_name=m) for m in yedek_modeller
  ]

  for idx, aktif_model in enumerate(aday_modeller):
    for deneme in range(3):
      try:
        ayarlar = {"temperature": 0.3, "max_output_tokens": 8192}
        yanit = aktif_model.generate_content(
            prompt, generation_config=ayarlar, stream=True
        )
        parcalar = []
        for parca in yanit:
          if parca.text:
            parcalar.append(parca.text)
            print(".", end="", flush=True)
        print(" tamam!")
        return (
            "".join(parcalar)
            .replace("```javascript", "")
            .replace("```js", "")
            .replace("```html", "")
            .replace("```", "")
            .strip()
        )
      except Exception as e:
        hata_metni = str(e)
        if "503" in hata_metni or "UNAVAILABLE" in hata_metni:
          bekleme = (deneme + 1) * 3
          print(
              f" [503 yoğunluk, {bekleme}sn sonra tekrar deneniyor...]",
              end="",
              flush=True,
          )
          time.sleep(bekleme)
        else:
          raise

    if idx + 1 < len(aday_modeller):
      print(
          f" [yedek modele geçiliyor: {yedek_modeller[idx]}]", end="", flush=True
      )

  raise RuntimeError("Tüm denemelerde 503 yoğunluk hatası alındı.")


# 3. Parça parça üretim (timeout ve boş yanıt riskini azaltır)
print("1/3 - app.js üretiliyor ", end="", flush=True)
app_js_prompt = """
Sadece saf JavaScript kodu yaz (açıklama veya markdown bloğu ekleme).
'eticaret_sepet' localStorage anahtarı altında [{id, ad, fiyat, gorsel, adet, stok}] dizisi yöneten ortak sepet motoru yaz.
Global fonksiyonlar:
- window.sepeteEkle = function(urun, adet = 1): sepette varsa adedini artırır, stok sınırını (urun.stok) aşmaz; sol üstte 3 saniye görünüp kaybolan "Ürün sepete eklendi!" Toast bildirimi gösterir; #sepet-sayac günceller.
- window.adetDegistir = function(id, delta): adedi değiştirir (0 veya altıysa siler, stok sınırını aşmaz), #sepet-sayac günceller ve window.onSepetGuncellendi && window.onSepetGuncellendi() çağırır.
- window.urunuSil = function(id): ürünü siler, #sepet-sayac günceller ve window.onSepetGuncellendi && window.onSepetGuncellendi() çağırır.
- window.sepetiTemizle = function(): sepeti sıfırlar ve #sepet-sayac'ı 0 yapar.
- window.sepetiGetir = function(): diziyi döndürür.
DOMContentLoaded anında #sepet-sayac içindeki toplam ürün adedini güncellesin.
"""
with open("app.js", "w", encoding="utf-8") as f:
    f.write(akisli_uret(app_js_prompt))

print("2/3 - cart.html üretiliyor ", end="", flush=True)
cart_prompt = f"""
Sadece saf HTML5 kodu yaz (açıklama veya markdown bloğu ekleme).
Aşağıdaki CyberGear tasarım bağlamına uyumlu, CSS/JS içine gömülü ve sonunda <script src="app.js"></script> bulunan cart.html üret.
İçerik:
- Aynı üst menü ve alt bilgi yapısı; sepet linki cart.html olsun ve <span id="sepet-sayac">0</span> bulunsun.
- Dinamik sepet tablosu: görsel, ad, birim fiyat, (- / +) butonları (adetDegistir çağırır), satır toplamı, sil butonu (urunuSil çağırır).
- Sepet boşsa "Sepetiniz şu an boş" mesajı ve "Alışverişe Dön" (index.html) linki.
- Kupon girişi: 'OGRENCI20' -> ara toplamdan %20 indirim, 'HOSGELDIN100' -> 100 TL indirim (ara toplamı geçmez), diğerlerinde kırmızı hata mesajı.
- Sipariş özeti: Ara Toplam, İndirim Tutarı, Kargo Ücreti (1500 TL üzeri 0 TL, altı 75 TL), KDV (%20), Genel Toplam ve "Ödemeye Geç" (checkout.html) butonu.
- window.onSepetGuncellendi tanımlayıp değişiklikte tabloyu ve özeti yeniden çizsin.

Bağlam:
{mevcut_baglam}
"""
with open("cart.html", "w", encoding="utf-8") as f:
    f.write(akisli_uret(cart_prompt))

print("3/3 - checkout.html üretiliyor ", end="", flush=True)
checkout_prompt = f"""
Sadece saf HTML5 kodu yaz (açıklama veya markdown bloğu ekleme).
Aşağıdaki CyberGear tasarım bağlamına uyumlu, CSS/JS içine gömülü ve sonunda <script src="app.js"></script> bulunan checkout.html üret.
İçerik:
- Aynı üst menü ve alt bilgi yapısı; sepet linki cart.html olsun ve <span id="sepet-sayac">0</span> bulunsun.
- Teslimat Adresi Formu: Ad Soyad, Telefon (05 ile başlayan 10-11 haneli kontrol), İl/İlçe, Açık Adres.
- İnteraktif Sanal Kredi Kartı: Kart Numarası (4'lü gruplar), Kart Sahibi, Son Kullanma Tarihi canlı önizleme; CVV alanına odaklanınca/tıklayınca CSS 3D flip ile arka yüzün dönmesi.
- Form doğrulama sonrası "Siparişi Onayla" tıklanınca sepetiTemizle() çağırılsın ve rastgele Sipariş Numarası (ör. #SP-2026-4819) ile sipariş özet fişi gösterilsin.

Bağlam:
{mevcut_baglam}
"""
with open("checkout.html", "w", encoding="utf-8") as f:
    f.write(akisli_uret(checkout_prompt))

# 4. 1. Adım HTML sayfalarına app.js bağlama
for sayfa in ["index.html", "product.html", "contact.html"]:
    if not os.path.exists(sayfa):
        continue
    with open(sayfa, "r", encoding="utf-8") as f:
        icerik = f.read()

    icerik = re.sub(
        r'(<a\b[^>]*href=["\'])[^"\']*([\'"])([^<]*(?:Sepet|sepet)[^<]*</a>)',
        r"\1cart.html\2\3",
        icerik,
    )

    if "app.js" not in icerik:
        if "</body>" in icerik:
            icerik = icerik.replace("</body>", '  <script src="app.js"></script>\n</body>', 1)
        else:
            icerik += '\n<script src="app.js"></script>\n'

    with open(sayfa, "w", encoding="utf-8") as f:
        f.write(icerik)
    print(f"Güncellendi: {sayfa}")

print("\nTamamlandı! 'python -m http.server 8000' ile http://localhost:8000 adresini açabilirsin.")