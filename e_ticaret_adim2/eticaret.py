import json
import os
import google.generativeai as genai

# 1. API Bağlantısı (Kendi AQ. ile başlayan anahtarını yaz; teslimde gizlemeyi unutma)
API_KEY = "api key"
genai.configure(api_key=API_KEY)

# Kotası boş olan model (çalışmazsa 'gemini-3.8-flash' veya 'gemini-2.5-flash' dene)
model = genai.GenerativeModel(model_name="gemini-3.5-flash")

varsayilan_talep = (
    "Modern, fütüristik bir oyuncu ekipmanları ve teknoloji mağazası (CyberGear) oluştur. "
    "Koyu tema (Dark Mode) üzerine neon turkuaz ve mor vurgular kullan. "
    "Ana sayfa, ürün detay ve iletişim sayfaları aynı üst menü (navbar) ve alt bilgi (footer) "
    "tasarımını paylaşsın. Ürünler ortak bir JSON dosyasından çekilsin; "
    "kategori filtreleme ve canlı arama çalışsın."
)

print("Mağaza konsepti (Örnek için Enter):")
magaza_talebi = input("> ").strip() or varsayilan_talep


def akisli_uret(prompt, json_modu=False):
    ayarlar = {"temperature": 0.4, "max_output_tokens": 16000}
    if json_modu:
        ayarlar["response_mime_type"] = "application/json"

    yanit = model.generate_content(prompt, generation_config=ayarlar, stream=True)
    parcalar = []
    for parca in yanit:
        if parca.text:
            parcalar.append(parca.text)
            print(".", end="", flush=True)
    print(" tamam!")
    return "".join(parcalar)


def urun_grubu_uret(baslangic_id, bitis_id):
    prompt = f"""
Kullanıcı talebine uygun, id'leri {baslangic_id} ile {bitis_id} arasında (dahil, toplam {bitis_id - baslangic_id + 1} adet) farklı ürünler içeren SAF bir JSON dizisi ([...]) üret.
Kategoriler: Klavye, Fare, Kulaklık, Monitör, Mikrofon, Aksesuar.
En az 3 ürünün stok değeri 5'in altında (1-4 arası) olsun.
Her nesnede kesinlikle şu anahtarlar olsun:
"id", "ad", "kategori", "fiyat", "eski_fiyat", "stok", "puan", "gorsel" ("https://placehold.co/600x400/1a1a2e/00f5d4?text=Urun+Adi"), "kisa_aciklama", "ozellikler" (3 kısa madde).

Mağaza talebi: {magaza_talebi}
"""
    metin = akisli_uret(prompt, json_modu=True)
    metin = metin.replace("```json", "").replace("```", "").strip()
    return json.loads(metin)


# 1. ADIM: 50 ÜRÜNÜ 25 + 25 OLARAK ÜRET
print("\n1-25 arası ürünler üretiliyor ", end="", flush=True)
grup1 = urun_grubu_uret(1, 25)

print("26-50 arası ürünler üretiliyor ", end="", flush=True)
grup2 = urun_grubu_uret(26, 50)

tum_urunler = grup1 + grup2
with open("products.json", "w", encoding="utf-8") as f:
    json.dump(tum_urunler, f, ensure_ascii=False, indent=2)

print(f"\nBaşarılı! products.json dosyasına toplam {len(tum_urunler)} ürün kaydedildi.")

# 2. ADIM: İSTERSEN HTML SAYFALARINI DA YENİDEN ÜRET
secim = input("\nHTML sayfaları da yeniden üretilsin mi? (Mevcut tasarımı korumak için H yaz): ").strip().lower()
if secim == "e":
    html_sistem = """
Sen kıdemli bir Frontend geliştiricisisin. products.json dosyasını (50 ürün) dinamik okuyan 3 HTML5 sayfası üret.
Sadece şu 3 ayraç etiketini ve altlarında saf HTML kodlarını ver:
===INDEX.HTML===
===PRODUCT.HTML===
===CONTACT.HTML===

Kurallar:
- CSS ve JS dosya içine gömülü, responsive, karanlık mod.
- 3 sayfada aynı Navbar (marka, Ana Sayfa, İletişim, Sepetim + <span id="sepet-sayac">0</span>) ve Footer.
- localStorage ile sepet sayacı tüm sayfalarda güncel kalsın.
- index.html: Hero banner, canlı arama, dinamik kategori filtreleri, fetch('products.json') ile kartlar (indirim rozeti, stok < 5 ise 'Son X ürün!', Detaylar -> product.html?id=..., Sepete Ekle).
- product.html: URLSearchParams ile id oku (geçersizse 'Ürün bulunamadı'), büyük görsel, özellik listesi (<ul>), stok sınırlı (-/+) adet seçici ve Sepete Ekle.
- contact.html: Mağaza bilgi kartları, en az 4 soruluk SSS akordeonu, boş alan ve e-posta doğrulamalı iletişim formu.
"""
    print("HTML sayfaları üretiliyor ", end="", flush=True)
    ham_cikti = akisli_uret(html_sistem + "\n\nTalep:\n" + magaza_talebi)

    dosyalar = [
        ("index.html", "===INDEX.HTML==="),
        ("product.html", "===PRODUCT.HTML==="),
        ("contact.html", "===CONTACT.HTML==="),
    ]
    for i, (dosya_adi, etiket) in enumerate(dosyalar):
        if etiket not in ham_cikti:
            print(f"HATA: {etiket} bulunamadı!")
            continue
        bas = ham_cikti.index(etiket) + len(etiket)
        son = ham_cikti.index(dosyalar[i + 1][1]) if (i + 1 < len(dosyalar) and dosyalar[i + 1][1] in ham_cikti) else len(ham_cikti)
        icerik = ham_cikti[bas:son].replace("```html", "").replace("```", "").strip()
        with open(dosya_adi, "w", encoding="utf-8") as f:
            f.write(icerik)
        print(f"Oluşturuldu: {dosya_adi}")

print("\nBitti! 'python -m http.server 8000' ile http://localhost:8000 adresini yenile.")