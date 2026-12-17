"""Pazarlamanın hazırladığı blog paketlerini sitenin güncel kalıbına uyarlar.

Kullanım (site kökünden):
    python3 tools/blog_paket_al.py "<açılmış paket klasörü>" <YYYY-AA-GG> [beklenen yazı sayısı]
    python3 tools/blog_uret.py

Alınan paketler: Esfera Blog Paketi (2026-12-08, 21 yazı), Blog Ek 1 Yükleme Paketi (2026-12-11, 50 yazı), Blog Ek 2 Yükleme Paketi (2026-12-15, 43 yazı; şablonla geldi).

Paketteki sayfalar eski bir kalıpla geldi (Google Fonts, eski base.css sürümü, çerez çubuğu sonda,
eski menü/alt bilgi). Bu araç her yazıdan yalnız İÇERİĞİ alır: <title>…ld+json bloğu, <style> bloğu
(bizimkinin üst kümesi: h3/tablo/.eb-kutu eklenmiş) ve 140px'lik ilk bölümden <footer>'a kadar olan
gövde. Geri kalanı (menü, çerez çubuğu, yazı tipi, alt bilgi) üreticinin son çıktısından gelir.

Berat kararları (2026-12-08): yayın tarihi 8 Aralık 2026; "Sorun ve Çözüm" kategorisi mevcut
"Yüzey Sorunları"na katılır, diğer üç kategori (Su Bazlı Rehber, Dış Mekân Ahşap, İç Mekân Ahşap)
yeni. Blog açılışına (1 Ocak 2027) kadar sitemap'e eklenmez. Başlık/URL/title/description değişmez
(pazarlamanın ricası).
Sonuç yazılar elle hazırlanmış "dış" yazılar gibi durur: kart bilgileri tools/blog_dis_yazilar.json.
"""
import glob, html, json, os, re, shutil, sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KALIP = os.path.join(KOK, "blog", "ahsap-kulube-boyama.html")   # üreticinin çıktısı: güncel kabuk
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos",
         "Eylül", "Ekim", "Kasım", "Aralık"]
KAT = {"Sorun ve Çözüm": "Yüzey Sorunları"}
BOLUM = '<section class="about-section" style="padding-top: 140px'

if len(sys.argv) not in (3, 4):
    sys.exit(__doc__)
P = sys.argv[1]
TARIH_ISO = sys.argv[2]
_y, _a, _g = (int(x) for x in TARIH_ISO.split("-"))
TARIH = f"{_g} {AYLAR[_a - 1]} {_y}"
BEKLENEN = int(sys.argv[3]) if len(sys.argv) == 4 else None
kabuk = open(KALIP, encoding="utf-8").read()


def arasi(s, bas, son, son_dahil=False):
    i = s.index(bas)
    j = s.index(son, i)
    return s[i:j + (len(son) if son_dahil else 0)]


def kat_cevir(s):
    for eski, yeni in KAT.items():
        s = s.replace(f"&nbsp;/&nbsp; {eski}</div>", f"&nbsp;/&nbsp; {yeni}</div>")
        s = s.replace(f'<div class="section-tag">{eski}</div>', f'<div class="section-tag">{yeni}</div>')
        s = s.replace(f'<span class="ilgili-etiket">{eski}</span>', f'<span class="ilgili-etiket">{yeni}</span>')
    return s


# Kartlar: başlık, özet, görsel alt metni paketteki karttan
kart_html = open(os.path.join(P, "blog-listesi-kartlari.html"), encoding="utf-8").read()
kartlar = []
for m in re.finditer(r'<a class="post-card" href="/(blog/[^"]+)">(.*?)</a>\s*(?=<a class="post-card"|$)', kart_html, re.S):
    yol, ic = m.group(1), m.group(2)
    g = lambda r: html.unescape(re.search(r, ic, re.S).group(1).strip())
    ad = os.path.basename(yol)[:-5]
    kartlar.append({
        "yol": yol,
        "etiket": KAT.get(g(r'post-card-tag">([^<]+)'), g(r'post-card-tag">([^<]+)')),
        "baslik": g(r'post-card-title">(.*?)</div>'),
        "ozet": g(r'post-card-desc">(.*?)</p>'),
        "hero": f"/img/blog/{ad}.jpg",
        "hero_alt": g(r'alt="([^"]*)"'),
        "hero_wh": [1400, 722],
        "og": f"/img/blog/{ad}-og.jpg",
        "tarih": TARIH, "tarih_iso": TARIH_ISO,
    })
assert kartlar and (BEKLENEN is None or len(kartlar) == BEKLENEN), len(kartlar)

for k in kartlar:
    ad = os.path.basename(k["yol"])[:-5]
    kaynak = glob.glob(os.path.join(P, f"*-{ad}", f"{ad}.html"))
    assert len(kaynak) == 1, ad
    s = open(kaynak[0], encoding="utf-8").read()
    s = s.replace("YAYIN-TARIHI", TARIH_ISO).replace("YAYIN TARİHİ", TARIH)
    # Ürün kutusu başlığı (Ar-Ge önerisi, Berat kararı 2026-12-17): eski şablonla gelen paketler de düzelir
    s = s.replace("Bu konuda işe yarayan ürünlerimiz", "Önerilen ürünlerimiz")
    s = kat_cevir(s)
    meta = arasi(s, "<title>", '<link rel="icon"')
    stil = arasi(s, "<style>", "</style>", son_dahil=True)
    govde = arasi(s, BOLUM, "<footer")
    out = (kabuk[:kabuk.index("<title>")] + meta
           + kabuk[kabuk.index('<link rel="icon"'):kabuk.index("<style>")] + stil
           + kabuk[kabuk.index("</style>") + len("</style>"):kabuk.index(BOLUM)]
           + govde + kabuk[kabuk.index("<footer"):])
    assert "YAYIN" not in out and "fonts.googleapis" not in out, ad
    open(os.path.join(KOK, k["yol"]), "w", encoding="utf-8").write(out)
    for son in ("", "-og"):
        shutil.copyfile(os.path.join(os.path.dirname(kaynak[0]), "img", f"{ad}{son}.jpg"),
                        os.path.join(KOK, "img", "blog", f"{ad}{son}.jpg"))
    print("yazıldı:", k["yol"])

# Kart listesi: yeni yazılar başa (en yeni önce), daha önce alınmışsa güncellenir
JS = os.path.join(KOK, "tools", "blog_dis_yazilar.json")
dis = json.load(open(JS, encoding="utf-8"))
yeni_yollar = {k["yol"] for k in kartlar}
dis = kartlar + [d for d in dis if d["yol"] not in yeni_yollar]
json.dump(dis, open(JS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("kart listesi:", len(dis), "dış yazı")
