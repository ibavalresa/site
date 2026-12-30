#!/usr/bin/env python3
"""İBAVALRESA blog sayfalarını üretir (yalnız TR, menüde değil).

blog.html ve blog/*.html, sss.html'nin menü/footer/script iskeletinden yeniden
üretilir; yazılar aşağıdaki POSTS listesinde (yeniden eskiye). Yeni yazı: POSTS'a
ekle, görseli img/blog/'a koy, site kökünden çalıştır:
    python3 tools/blog_uret.py
Blog sayfalarını elle düzenleme; bir sonraki çalıştırmada üzerine yazılır.

İSTİSNA — dışarıdan gelen yazılar: tools/blog_dis_yazilar.json'daki yazıların
HTML dosyaları blog/ altında elle hazırlanmış hâlleriyle durur ve bu üretici
onları YENİDEN YAZMAZ. Yalnız blog.html listesine kartlarını ve Blog şemasına
girdilerini ekler, böylece blog.html her üretimde eksiksiz kalır. Böyle bir
yazının metnini değiştirmek gerekirse kendi dosyasını düzenleyin; kart
bilgisi (başlık, özet, görsel, tarih) değişiyorsa JSON'u da güncelleyin.
"""
import json, re, html, os

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.ibavalresa.com.tr"
src = open(os.path.join(KOK, "sss.html"), encoding="utf-8").read()

# ── iskelet: menü (body başı → sayfa içeriği) ve footer+scriptler ──
body_start = src.index("<body>")
nav_end = src.index("<!-- ── PAGE HERO (text) ── -->")
foot_start = src.index("<footer>")
nav = src[body_start:nav_end]
foot = src[foot_start:]
head_tail = src[src.index('<link rel="icon"'):src.index("<style>")]   # favicon, font, base.css

def mutlak(s):
    # /blog/ altında da çalışsın: göreli yolları kökten başlat
    s = re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:|javascript:|data:)([^"]+)"', r'\1="/\2"', s)
    s = re.sub(r'\sdata-en="[^"]*"', "", s)          # kullanılmayan çeviri notları
    s = s.replace("location.href='/en/faq.html'", "location.href='/en/'")
    return s

nav, foot, head_tail = mutlak(nav), mutlak(foot), mutlak(head_tail)

CSS = """
.section-tag { display: inline-flex; align-items: center; gap: 8px; font-size: 12px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--accent); }
.section-tag::before { content: ""; width: 22px; height: 1px; background: var(--accent); opacity: .5; }
.blog-h1 { font-size: clamp(32px, 4.5vw, 52px); font-weight: 800; letter-spacing: -1.5px; line-height: 1.06; color: var(--text); margin: 20px 0 22px; max-width: 820px; text-wrap: balance; }
.blog-meta { font-size: 13.5px; color: var(--text3); margin-top: 18px; }
.crumb { font-size: 13px; color: var(--text3); margin-bottom: 22px; }
.crumb a { color: var(--text2); text-decoration: none; }
.crumb a:hover { color: var(--accent); }

/* Blog listesi */
.post-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 24px; }
.post-card { display: flex; flex-direction: column; border: 1px solid var(--border); border-radius: 14px; overflow: hidden; background: #fff; text-decoration: none; color: inherit; transition: transform .35s cubic-bezier(.22,.68,0,1), box-shadow .35s; }
.post-card:hover { transform: translateY(-4px); box-shadow: 0 18px 40px rgba(13,13,16,.10); }
.post-card img { display: block; width: 100%; height: auto; aspect-ratio: 1400 / 722; object-fit: cover; border-bottom: 1px solid var(--border); }
.post-card-body { padding: 24px 26px 26px; display: flex; flex-direction: column; gap: 10px; flex: 1; }
.post-card-tag { font-size: 11px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: var(--accent); }
.post-card-title { font-size: 21px; font-weight: 800; letter-spacing: -.5px; line-height: 1.2; color: var(--text); }
.post-card-desc { font-size: 14.5px; line-height: 1.65; color: var(--text2); }
.post-card-foot { margin-top: auto; padding-top: 8px; display: flex; justify-content: space-between; align-items: center; font-size: 13px; color: var(--text3); }
.post-card-foot span:last-child { color: var(--accent); font-weight: 600; }

/* Yazı */
.post-hero { margin: 8px 0 0; border-radius: 16px; overflow: hidden; border: 1px solid var(--border); background: #fff; }
.post-hero img { display: block; width: 100%; height: auto; }
.post-body { max-width: 760px; }
.post-body p { font-size: 17px; line-height: 1.75; color: var(--text2); margin-bottom: 18px; text-wrap: pretty; }
.post-body p strong, .post-body li strong { color: var(--text); }
.post-body ul, .post-body ol { margin: 4px 0 22px; padding-left: 22px; display: grid; gap: 10px; }
.post-body li { font-size: 17px; line-height: 1.7; color: var(--text2); padding-left: 4px; }
.post-body li::marker { color: var(--accent); font-weight: 700; }
.post-body h2 + p { margin-top: 0; }
.post-body .post-h2 { margin-top: 8px; }
.post-body > * + .post-h2 { margin-top: 40px; }
.post-ek { margin: 8px 0 32px; border-radius: 16px; overflow: hidden; border: 1px solid var(--border); background: #fff; }
.post-ek img { display: block; width: 100%; height: auto; }
.post-figcap { font-size: 13px; color: var(--text3); padding: 12px 18px; border-top: 1px solid var(--border); }
.post-body a { color: var(--accent); text-decoration: none; border-bottom: 1px solid rgba(38,53,140,.3); }
.post-body a:hover { border-bottom-color: var(--accent); }
.post-h2 { font-size: clamp(24px, 2.6vw, 32px); font-weight: 800; letter-spacing: -1px; line-height: 1.15; color: var(--text); margin: 0 0 12px; text-wrap: balance; }
.post-sub { font-size: 16px; line-height: 1.65; color: var(--text2); max-width: 720px; margin-bottom: 28px; }

.pdf-box { display: flex; align-items: center; justify-content: space-between; gap: 24px; flex-wrap: wrap; max-width: 760px; margin: 30px 0 4px; padding: 22px 26px; border-radius: 14px; background: #f5f5f7; border: 1px solid var(--border); }
.pdf-box-title { font-size: 17px; font-weight: 700; color: var(--text); letter-spacing: -.3px; }
.pdf-box-meta { font-size: 13.5px; color: var(--text3); margin-top: 3px; }

/* Kategori başlığı ve bloğu (blog listesi) */
.kat-blok + .kat-blok { margin-top: 52px; }
.kat-blok[hidden] { display: none; }
.kat-baslik { display: flex; align-items: baseline; gap: 14px; margin: 0 0 20px; }
.kat-baslik h2 { font-size: 22px; font-weight: 800; letter-spacing: -.5px; color: var(--text); margin: 0; white-space: nowrap; }
.kat-baslik .kat-sayi { font-size: 13px; color: var(--text3); white-space: nowrap; }
.kat-baslik::after { content: ""; flex: 1; height: 1px; background: var(--border); }

/* Günün okuma önerisi — seçicinin altında, ayın gününe göre değişir */
.gunun { display: flex; align-items: center; gap: 30px; margin-top: 30px; padding: 22px 26px; border: 1px solid rgba(38,53,140,.18); background: #f4f5fb; border-radius: 14px; text-decoration: none; color: inherit; transition: border-color .2s, transform .2s; }
.gunun:hover { border-color: var(--accent); transform: translateY(-2px); }
.gunun img { display: block; width: 208px; height: auto; aspect-ratio: 1400 / 722; object-fit: cover; border-radius: 8px; flex-shrink: 0; order: 2; }
.gunun-metin { flex: 1; min-width: 0; }
.gunun-ust { display: flex; align-items: baseline; gap: 10px; font-size: 11px; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--accent); margin-bottom: 7px; }
.gunun-ust span { font-weight: 600; letter-spacing: .04em; color: var(--text3); }
.gunun-ad { font-size: 17.5px; font-weight: 700; letter-spacing: -.3px; line-height: 1.3; color: var(--text); }
.gunun-ozet { font-size: 14px; line-height: 1.6; color: var(--text2); margin-top: 6px; }
@media (max-width: 600px) { .gunun { flex-direction: column; align-items: stretch; gap: 16px; } .gunun img { width: 100%; order: 0; } }

/* Kategori seçici — listenin üstünde, yazıları süzer */
.kat-sec { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 28px; }
.kat-sec a { display: inline-flex; align-items: baseline; gap: 7px; padding: 9px 16px; border: 1px solid var(--border); border-radius: 999px; font-size: 13.5px; font-weight: 600; color: var(--text2); text-decoration: none; transition: border-color .2s, color .2s, background .2s; }
.kat-sec a:hover { border-color: var(--accent); color: var(--accent); }
.kat-sec a[aria-current="true"] { background: var(--accent); border-color: var(--accent); color: #fff; }
.kat-sec a i { font-style: normal; font-size: 12px; font-weight: 500; opacity: .62; }

/* İlgili yazılar — paket yazılarındaki .ilgili ile birebir aynı */
.ilgili { max-width: 760px; margin-top: 46px; }
.ilgili-liste { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 14px; }
.ilgili-liste a { display: block; padding: 18px 20px; border: 1px solid var(--border); border-radius: 12px; text-decoration: none; background: #fff; transition: border-color .2s, transform .2s; }
.ilgili-liste a:hover { border-color: var(--accent); transform: translateY(-2px); }
.ilgili-etiket { display: block; font-size: 11px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: var(--accent); margin-bottom: 6px; }
.ilgili-ad { display: block; font-size: 15.5px; font-weight: 700; line-height: 1.35; color: var(--text); }

/* Tablo ve SSS — paket yazılarının stil bloğuyla aynı */
.post-body table { width: 100%; border-collapse: collapse; margin: 6px 0 24px; font-size: 15px; line-height: 1.5; }
.post-body th, .post-body td { border-bottom: 1px solid var(--border); padding: 10px 12px; text-align: left; vertical-align: top; color: var(--text2); }
.post-body th { font-size: 12px; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--text); background: #f6f6f8; }
@media (max-width: 600px) { .post-body table { display: block; overflow-x: auto; white-space: nowrap; } }
.sss { max-width: 760px; margin-top: 46px; }
.sss details { border-top: 1px solid var(--border); }
.sss details:last-of-type { border-bottom: 1px solid var(--border); }
.sss summary { cursor: pointer; list-style: none; padding: 18px 36px 18px 0; position: relative; font-size: 17px; font-weight: 700; color: var(--text); letter-spacing: -.2px; }
.sss summary::-webkit-details-marker { display: none; }
.sss summary::after { content: "+"; position: absolute; right: 4px; top: 14px; font-size: 22px; font-weight: 400; color: var(--accent); }
.sss details[open] summary::after { content: "–"; }
.sss details p { font-size: 16px; line-height: 1.7; color: var(--text2); margin: 0 0 18px; }

.nw { white-space: nowrap; }

.renk-aile { margin-top: 30px; }
.renk-aile-ad { font-size: 19px; font-weight: 700; letter-spacing: -.3px; line-height: 1.3; color: var(--text); margin: 0 0 10px; }
.renk-aile-ad span { font-weight: 500; color: var(--text3); }
.renk-serit { display: flex; height: 34px; border-radius: 8px; overflow: hidden; border: 1px solid var(--border); margin-bottom: 12px; }
.renk-serit span { flex: 1; }
.renk-aile p { margin: 0; }

.post-note { max-width: 760px; margin-top: 22px; font-size: 13.5px; line-height: 1.6; color: var(--text3); }
@media (max-width: 600px) { .pdf-box { flex-direction: column; align-items: stretch; } .pdf-box .btn-primary { justify-content: center; } }
"""

def sayfa(*, yol, title, desc, og_img, og_type, schema, icerik):
    url = SITE + "/" + yol
    e = html.escape
    head = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(title)}</title>
<link rel="canonical" href="{url}">
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="İBAVALRESA">
<meta property="og:locale" content="tr_TR">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}{og_img}">
"""
    for sc in schema:
        head += '<script type="application/ld+json">' + json.dumps(sc, ensure_ascii=False) + "</script>\n"
    head += "\n" + head_tail + "<style>" + CSS + "</style>\n"
    nav_js = '<script src="/js/nav-line.js' + re.search(r'/js/nav-line\.js(\?v=[0-9a-f]+)', src).group(1) + '" defer></script>\n'
    out = head + nav_js + "</head>\n" + nav + icerik + "\n" + foot
    p = os.path.join(KOK, yol)
    os.makedirs(os.path.dirname(p) or KOK, exist_ok=True)
    open(p, "w", encoding="utf-8").write(out)
    print("yazıldı:", yol, len(out))

# ── yazılar (yeniden eskiye) ──
ARROW = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg>'
org = {"@type": "Organization", "name": "İBAVALRESA", "url": SITE + "/", "logo": SITE + "/assets/logos/ibavalresa-black.png"}

def cta(ust, baslik):
    return f"""
<section class="about-section" style="border-top:none; padding-top:8px; padding-bottom:64px;">
  <div class="section-inner">
    <div class="faq-cta" style="display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap;max-width:760px;border:1px solid rgba(38,53,140,0.18);background:#f4f5fb;border-radius:14px;padding:24px 28px;">
      <div><div style="font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin-bottom:4px;">{ust}</div>
        <div style="font-size:18px;font-weight:700;letter-spacing:-.4px;color:var(--text);">{baslik}</div></div>
      <a class="btn-primary" href="/iletisim.html"><span>Bize Ulaşın</span>{ARROW}</a>
    </div>
  </div>
</section>
"""

def ilgili(*yollar):
    """İlgili yazılar bloğu. Başlık ve etiket üretim sırasında doldurulur,
    böylece listede henüz tanımlanmamış yazılara da bağlantı verilebilir."""
    return "<!--ILGILI:" + ",".join(yollar) + "-->"


def sss_blok(liste):
    """Sık sorulan sorular bloğu; aynı liste FAQPage şemasına da girer (paket yazılarındaki .sss ile aynı biçim)."""
    return ('    <div class="sss">\n      <h2 class="post-h2">Sık sorulan sorular</h2>\n'
            + "".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(c)}</p></details>\n" for q, c in liste)
            + '    </div>\n')


def bas(p):
    return f"""
<section class="about-section" style="padding-top: 140px; padding-bottom: 20px; border-top: none;">
  <div class="section-inner">
    <div class="crumb"><a href="/blog.html">Blog</a> &nbsp;/&nbsp; {p['etiket']}</div>
    <div class="section-tag">{p['etiket']}</div>
    <h1 class="blog-h1">{p['h1']}</h1>
    <p class="about-lead" style="max-width:760px;">{p['lead']}</p>
    <div class="blog-meta"><time datetime="{p['tarih_iso']}">{p['tarih']}</time>{(' · Güncellendi: <time datetime="' + p['guncel_iso'] + '">' + p['guncel'] + '</time>') if p.get('guncel_iso') else ''} · İBAVALRESA</div>
  </div>
</section>
"""

# Dışarıdan gelen, elle hazırlanmış yazılar (üretilmez, yalnız listelenir)
DIS = json.load(open(os.path.join(KOK, "tools", "blog_dis_yazilar.json"), encoding="utf-8"))
for d in DIS:
    d["hero_wh"] = tuple(d["hero_wh"])

POSTS = []

ESFERA_KAT = "https://esfera.com.tr/urun-katalogu/"

# 10) Ahşap kulübe ve hobi uygulamaları — ekibin metni (2026-11-27), hafif dil düzeltmesi.
#    Kapak: Pazarlama fotoğrafı (09.12.2026). Yazı içi şema: tools/ahsap-kulube-semasi.html → img/blog/ahsap-kulube-renkli-vernik-sema.jpg (kapağın üzerine render etme).
p = dict(yol="blog/ahsap-kulube-boyama.html", etiket="Uygulama Rehberi",
         baslik="Ahşap Kulübe Boyamalarında ve Hobi Uygulamalarında Nelere Dikkat Edilmelidir?",
         h1="Ahşap kulübe boyamalarında ve hobi uygulamalarında nelere dikkat edilmelidir?",
         lead="Bir ahşap kulübe inşa ettiniz ama nasıl boyayacağınızı bilmiyor musunuz? Esfera Dış Cephe Vernikli Ahşap Koruyucu ile uygulamanın ayrıntılarını ve avantajlarını adım adım anlatıyoruz.",
         ozet="Ahşap kulübe nasıl boyanır? Zımparadan inceltme oranına, kat sayısından renk koyulaşmasına Esfera Dış Cephe Vernikli Ahşap Koruyucu ile adım adım uygulama.",
         desc="Ahşap kulübe ve hobi uygulamalarında boyama: 220–400 zımpara, Esfera Dış Cephe Vernikli Ahşap Koruyucu Serisi (7035XX) ile %20'ye kadar su inceltme, kat sayısı ve renk koyulaşması.",
         tarih_iso="2026-11-27", tarih="27 Kasım 2026",
         hero="/img/blog/ahsap-kulube-renkli-vernik.jpg?v=2", hero_wh=(1400, 722),
         hero_alt="Ahşap kulübe duvarında üst tahtalar tik renkli vernikle boyanmış, fırça bir sonraki tahtayı boydan boya boyuyor; alttaki tahtalar ham",
         og="/img/blog/ahsap-kulube-renkli-vernik-og.jpg?v=2")
p["govde"] = bas(p) + f"""
<section class="about-section" style="border-top:none; padding-top:12px;">
  <div class="section-inner">
    <figure class="post-hero"><img src="{p['hero']}" alt="{p['hero_alt']}" width="1400" height="722" fetchpriority="high"><figcaption class="post-figcap">Her tahta baştan sona tek seferde boyanır; yarıda bırakılan yerde ek izi kalır.</figcaption></figure>
    <div class="post-body" style="margin-top:40px;">
      <p><a href="{ESFERA_KAT}" target="_blank" rel="noopener">Esfera Dış Cephe Vernikli Ahşap Koruyucu (Renkli Vernik) Serisi (7035XX)</a> standart olarak 11 renkte sunulur; isteğe bağlı renklendirmelerle sonsuz renk çeşitliliği sağlanabilir. Kafa karışıklığı olmaması için bu yazıda <strong>703505 Tik</strong> rengi üzerinden ilerliyoruz.</p>

      <h2 class="post-h2">Yüzey hazırlığı</h2>
      <p>İnşası tamamlanmış, üzerinde boya, vernik, yağ ya da benzeri bir kirlilik bulunmayan kulübe yüzeylerinde gözenekleri açmak için <strong>220–400 kumlu zımpara</strong> yapılmalıdır. Bu işlem, uygulanacak renkli verniğin yapışma performansını artırır.</p>

      <h2 class="post-h2">Uygulama</h2>
      <ol>
        <li>Yüzey hazırlığı yapılan ahşaba Esfera 703505 Tik; fırça, rulo, tabanca ya da bezle uygulanabilir. Uygulama koşullarına bağlı olarak <strong>%20'ye kadar su</strong> ile inceltilebilir.</li>
        <li>Kuruma tamamlandığında yoklama zımparası yapılarak 2. kat uygulanabilir.</li>
        <li>Ortalama <strong>3 kata kadar</strong> uygulama yapılması önerilir.</li>
      </ol>

      <h2 class="post-h2">Uyarı: her kat rengi koyulaştırır</h2>
      <p>Her katta yeni bir renk katmanı oluştuğu için renk koyulaşır. Beklenmedik sonuçlardan kaçınmak için geniş yüzeye geçmeden önce küçük bir alanda deneme yaparak kat sayısını, inceltme oranını ve uygulama aparatını belirlemeniz önerilir. Denemede uygulanan yöntemden sapmadığınız sürece aynı rengi her uygulamada yakalayabilirsiniz.</p>
      <figure class="post-ek"><img src="/img/blog/ahsap-kulube-renkli-vernik-sema.jpg" alt="Ahşap kulübenin yarısı ham, yarısı tik renkli vernikli; yanında üç uygulama adımı ve kat sayısıyla koyulaşan renk örnekleri" width="1400" height="722" loading="lazy"><figcaption class="post-figcap">Renk örnekleri yaklaşıktır; kat arttıkça koyulaşmayı göstermek içindir.</figcaption></figure>
    </div>
  </div>
</section>
""" + ilgili("blog/ahsap-ev-boya-tadilati.html", "blog/ahsap-ev-ureticileri-neden-esfera.html", "blog/renk-farki-ve-renk-kiyaslama.html") + cta("Teknik destek", "Kulübeniz için doğru rengi ve sistemi birlikte seçelim")
POSTS.append(p)

# 9) Ahşap ev üreticileri neden Esfera'yı tercih eder — ekibin metni (2026-11-27), hafif dil düzeltmesi.
#    Kapak: Pazarlama fotoğrafı (09.12.2026); eski şema tools/esfera-tercih-semasi.html kullanılmıyor.
p = dict(yol="blog/ahsap-ev-ureticileri-neden-esfera.html", etiket="Ürün Teknolojisi",
         baslik="Ahşap Ev Üreticileri Neden Esfera Ürünlerini Tercih Eder?",
         h1="Ahşap ev üreticileri neden Esfera ürünlerini tercih eder?",
         lead="Ahşap ev üreticisi müşterilerimizle yaptığımız görüşmeler ve anket sonuçları, Esfera ürünlerinin neden tercih edildiğine dair beş ortak neden ortaya koyuyor.",
         ozet="Dayanım, kolay uygulama, yalın ürün çeşidi, doğal görünüm ve yüksek teknoloji: ahşap ev üreticilerinin Esfera'yı seçme nedenleri.",
         desc="Ahşap ev üreticileri neden Esfera ahşap boya ve verniklerini tercih ediyor? Müşteri görüşmeleri ve anketlerde öne çıkan beş neden: dayanım, kolay uygulama, yalın ürün çeşidi, doğal görünüm, yüksek teknoloji.",
         tarih_iso="2026-11-27", tarih="27 Kasım 2026",
         hero="/img/blog/ahsap-ev-ureticileri-esfera.jpg?v=2", hero_wh=(1400, 722),
         hero_alt="Akdeniz bahçesinde, tik tonunda verniklenmiş yatay cephe tahtalarıyla yeni yapılmış küçük ahşap ev",
         og="/img/blog/ahsap-ev-ureticileri-esfera-og.jpg?v=2")
p["govde"] = bas(p) + f"""
<section class="about-section" style="border-top:none; padding-top:12px;">
  <div class="section-inner">
    <figure class="post-hero"><img src="{p['hero']}" alt="{p['hero_alt']}" width="1400" height="722" fetchpriority="high"><figcaption class="post-figcap">Doğal ahşap görünümü, ahşap ev üreticilerinin Esfera'yı tercih etme nedenlerinden biri.</figcaption></figure>
    <div class="post-body" style="margin-top:40px;">
      <h2 class="post-h2">Yüksek dayanım</h2>
      <p>Esfera ürünleriyle yapılan uygulamalar uzun süre yeniden tadilat gerektirmez; ürünler ahşabı doğallığıyla birlikte korur.</p>

      <h2 class="post-h2">Kolay uygulanabilirlik</h2>
      <p>Esfera ürünleri kolay uygulanır, fırça izi bırakmaz ve hızlı kurur. Bu da verimli üretim için avantaj sağlar.</p>

      <h2 class="post-h2">Yalın ürün çeşitliliği</h2>
      <p>Ahşap işleyen firmaların pek çok ihtiyacına yeterli sayıda ürünle yanıt verilir. Aynı ürünle farklı uygulamalar yapılabilmesi, üretimde yalınlığı korur.</p>

      <h2 class="post-h2">Doğal görünüm</h2>
      <p>Esfera ürünleri ahşabın doğal dokusunu koruyarak ve harelerini ön plana çıkararak renklendirir, ahşabın ömrünü uzatır. Bu, ahşap işleyen pek çok firmanın ürünlerimizi tercih etmesindeki önemli etkenlerden biridir.</p>

      <h2 class="post-h2">Yüksek teknoloji</h2>
      <p>Esfera ürünleri yüksek otomasyonlu <a href="/uretim-ve-teknoloji.html">üretim hattımızda</a> üretilir. Bu sayede üretim standart kalır ve ürünlere hızlı erişim sağlanır.</p>

      <p>Ürünlerin tamamı için <a href="{ESFERA_KAT}" target="_blank" rel="noopener">Esfera ürün kataloğuna</a> göz atabilirsiniz.</p>
    </div>
  </div>
</section>
""" + ilgili("blog/ahsap-ev-boya-tadilati.html", "blog/spor-salonu-parke-vernik-yenileme.html", "blog/su-bazli-boyaya-gecis.html") + cta("Ahşap ev üreticileri için", "Üretiminize uygun sistemi birlikte seçelim")
POSTS.append(p)

# 8) Ahşap ev boya tadilatı — ekibin metni (2026-11-27), hafif dil düzeltmesi.
#    Kapak: Pazarlama fotoğrafı (09.12.2026); eski şema tools/ahsap-ev-tadilat-semasi.html kullanılmıyor.
p = dict(yol="blog/ahsap-ev-boya-tadilati.html", etiket="Uygulama Rehberi",
         baslik="Ahşap Ev Boya Tadilatı Ne Zaman ve Nasıl Yapılmalıdır?",
         h1="Ahşap ev boya tadilatı ne zaman ve nasıl yapılmalıdır?",
         lead="Ahşap evlerde dış yüzeylerin düzenli olarak yeniden boyanması ve verniklenmesi gerekir. Tadilata ne zaman karar verileceğini ve uygulamanın adım adım nasıl yapılacağını anlatıyoruz.",
         ozet="Hangi cephe tadilat ister, hangisine lokal müdahale yeter? Zımparadan renklendirici ve dış mekân verniğine, ahşap ev boya tadilatı adım adım.",
         desc="Ahşap boyası ne zaman yenilenir, ahşap ev boya tadilatı nasıl yapılır? Cephelerin incelenmesi, iklimin etkisi, zımpara, Esfera Ahşap Renklendirici ve Dış Mekan Şeffaf Vernik ile adım adım uygulama.",
         tarih_iso="2026-11-27", tarih="27 Kasım 2026",
         hero="/img/blog/ahsap-ev-boya-tadilati.jpg?v=2", hero_wh=(1400, 722),
         hero_alt="Ahşap ev köşesi: korunaklı cephe bal tonunda, güneş alan cephede kalkmış eski boya zımpara bloğuyla alınıyor",
         og="/img/blog/ahsap-ev-boya-tadilati-og.jpg?v=2")
p["govde"] = bas(p) + f"""
<section class="about-section" style="border-top:none; padding-top:12px;">
  <div class="section-inner">
    <figure class="post-hero"><img src="{p['hero']}" alt="{p['hero_alt']}" width="1400" height="722" fetchpriority="high"><figcaption class="post-figcap">Cepheler aynı hızda yıpranmaz: güneş alan yüz tadilat ister, korunaklı yüze lokal müdahale yetebilir.</figcaption></figure>
    <div class="post-body" style="margin-top:40px;">
      <p>Bir ahşap ev sahibiyseniz, ahşap yüzeylerin düzenli olarak yeniden boyanması ve verniklenmesi gerektiğini bilirsiniz. Bu süreci doğru biçimde yürütmek profesyoneller için bile zaman zaman zorlayıcıdır. Bu yazıda size yol göstermek istiyoruz. Her şeyden önce, ahşap evinizin boya tadilatında <a href="{ESFERA_KAT}" target="_blank" rel="noopener">Esfera ürünlerini</a> kullanarak ilk adımı doğru atabilirsiniz.</p>

      <h2 class="post-h2">Tadilat gerçekten gerekli mi?</h2>
      <p>İlk aşama, tadilatın gerçekten gerekip gerekmediğine karar vermektir. Bunun için evinizin ya da ahşap kaplamalı yapınızın tüm yüzeylerini ayrıntılı olarak incelemeniz gerekir. Evin cepheleri arasında yıpranma bakımından farklar görülebilir; bunun nedeni, cephelerin farklı miktarlarda UV ışınlarına, yağışa ya da rüzgâra maruz kalmasıdır. Bu yüzden her cepheyi ayrı ayrı değerlendirmek gerekir. Aynı evde bir cephe ikinci tadilatını beklerken, başka bir cephe ilk tadilatını bekliyor olabilir.</p>

      <h2 class="post-h2">Ahşap boyası ne zaman yenilenmelidir?</h2>
      <ul>
        <li>Vernikli ve boyalı alanlardaki çatlakların miktarına ve boyanın ahşaba hâlâ yapışıp yapışmadığına bakılmalıdır. Kenar ve köşelerde ya da küçük alanlarda başlayan hafif dökülme veya çatlaklara lokal müdahale yapılabilir; kapsamlı bir tadilata gerek olmayabilir.</li>
        <li>Ahşap boyasız biçimde ortaya çıkmaya başlamışsa ve genel yüzeydeki boyada kalkmalar oluşmuşsa, her malzemede olduğu gibi bu boyanın da kullanım ömrü dolmuştur; tadilat yapılması gerekir.</li>
        <li>Bu konudaki en kritik etken, ahşabın maruz kaldığı iklim ve coğrafyadır. Yüksek sıcaklığa, yoğun yağışa ve dik gelen UV ışınlarına maruz kalan yüzeyler daha erken yenileme ister.</li>
        <li>Daha az güneş gören ve daha az yağış alan bölgelerdeki ahşaplarda yenileme süreleri daha uzun olabilir.</li>
      </ul>

      <h2 class="post-h2">Ahşap ev boya tadilatı adım adım</h2>
      <p>Tadilata karar verildiyse aşama aşama başlayabiliriz:</p>
      <ol>
        <li><strong>Temizlik ve zımpara:</strong> Yüzeydeki eski boya, vernik, yağ ve benzeri uygulama kalıntıları zımparalanarak uzaklaştırılmalıdır. Zımparalamada kalın kumlu zımpara kullanılabilir; ahşabı fazla aşındırmayan her yöntem uygundur.</li>
        <li><strong>Renklendirme:</strong> Temizlenen ahşaba, <strong>Esfera Dış Cephe Ahşap Koruyucu (Emprenye) Serisi (7034XX)</strong> renkleri arasından zevkinize uygun renk seçilerek uygulamaya başlanabilir. Bu uygulamayla ahşabın güneşten gelen UV ışınlarına karşı dayanımı artırılır; ahşap mantar, küf ve böcek gibi çevresel etmenlere karşı da korunur.</li>
        <li><strong>Bez ya da fırça:</strong> Renklendirmenin bez ya da fırçayla yapılması, ürünün ahşaba daha iyi nüfuz etmesi açısından önemlidir.</li>
        <li><strong>Vernik:</strong> Renklendirmeden sonra ahşabın yağmur, kar, rüzgâr gibi hava olaylarından korunabilmesi için vernik uygulanmalıdır. Bunun için <strong>Esfera Dış Mekan Şeffaf Vernik (70020X)</strong> ürünleri seçilmelidir.</li>
        <li><strong>İlk kat fırçayla:</strong> Verniğin ilk katı fırçayla uygulandığında ahşaba nüfuzu artar. İsteğe bağlı olarak tabancayla ince katlar hâlinde de uygulanabilir.</li>
        <li><strong>Kat sayısı:</strong> Vernik 2 ila 3 kat uygulanabilir.</li>
      </ol>
      <p>Bu uygulamayla, çevre ve iklim koşullarına bağlı olarak değişmekle birlikte, ahşabınızı uzun süre koruyabilirsiniz.</p>
    </div>
  </div>
</section>
""" + ilgili("blog/ahsap-ev-dis-cephe-boyama.html", "blog/dis-mekan-ahsap-bakimi-yenileme.html", "blog/dis-mekan-ahsap-boya-soyulmasi.html") + cta("Teknik destek", "Ahşap evinizin tadilatını birlikte planlayalım")
POSTS.append(p)

# 7) Valresa Duygu Çarkı — tasarım ekibinin aracı, sitenin görünümüyle yazının içinde.
#    Veri: tools/duygu_carki_veri.json (ekip yeni sürüm gönderince: tools/duygu_carki_veri_al.py <html>),
#    görünüm/davranış: tools/duygu_carki.css + tools/duygu_carki.js (buradan gömülür, ayrı .js dosyası yok).
DC_VERI = json.load(open(os.path.join(KOK, "tools", "duygu_carki_veri.json"), encoding="utf-8"))
DC_CSS = open(os.path.join(KOK, "tools", "duygu_carki.css"), encoding="utf-8").read()
DC_JS = open(os.path.join(KOK, "tools", "duygu_carki.js"), encoding="utf-8").read().replace(
    "__VERI__", json.dumps(DC_VERI, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
p = dict(yol="blog/mobilyada-renk-secimi-duygu-carki.html", etiket="Renk Trendleri",
         baslik="Mobilyada Renk Seçimi: Mekân Ne Hissettirsin? Valresa Duygu Çarkı",
         h1='Mobilyada renk seçimi: <span class="nw">Mekân ne hissettirsin?</span>',
         lead="Renk seçimine tondan değil, mekânın vermesi gereken histen başlamak kararı kolaylaştırır. Valresa Duygu Çarkı, 2026–2027 Renk Trendleri koleksiyonunu sekiz duyguya göre düzenliyor.",
         ozet="Ferahlıktan zarafete sekiz duygu: Valresa Duygu Çarkı ile mobilya rengini mekânın hissettirmesi gerekenden başlayarak seçin.",
         desc="Mobilyada renk seçimi için Valresa Duygu Çarkı: ferahlık, huzur, güven, tazelik, neşe, sıcaklık, tutku ve zarafet duygularına göre 2026–2027 trend renkleri.",
         tarih_iso="2026-11-23", tarih="23 Kasım 2026",
         hero="/img/blog/valresa-duygu-carki.jpg", hero_wh=(1400, 722),
         hero_alt="Valresa Duygu Çarkı: ortada sekiz duygu, çevresinde alt başlıklar, dışta renk tonları",
         og="/img/blog/valresa-duygu-carki-og.jpg")
p["govde"] = bas(p) + """
<section class="about-section" style="border-top:none; padding-top:12px; padding-bottom:12px;">
  <div class="section-inner">
    <div class="post-body">
      <p>Valresa Duygu Çarkı, <a href="/blog/valresa-renk-trendleri-2026-2027.html">Valresa 2026–2027 Renk Trendleri</a> koleksiyonunu duygulara göre düzenler. Koleksiyon, renk makinesi sistemlerinde en çok tercih edilen renklerden oluşur. Burada tonlar sekiz duygu ve bu duyguların alt başlıkları altında toplanır.</p>
    </div>
  </div>
</section>

<section class="about-section" style="border-top:none; padding-top:8px;">
  <div class="section-inner dc">
    <div class="dc-bar"><div class="dc-sekmeler" role="navigation" aria-label="Görünüm"><a id="sekme-sec" href="#sec">Adım adım seç</a><a id="sekme-cark" href="#cark">Çarkın tamamını gör</a></div></div>
    <div class="dc-secici" id="gor-sec" aria-label="Adım adım seçim"></div>
    <div class="dc-sahne" id="gor-cark" aria-label="Çarkın tamamı" hidden>
      <div class="cark-kutu"><svg id="cark" viewBox="-345 -345 690 690" role="group" aria-label="Duygu çarkı: içte duygular, ortada alt duygular, dışta tonlar"></svg></div>
      <aside class="panel" id="panel" aria-live="polite"></aside>
    </div>
    <noscript><p class="post-note">Duygu Çarkı'nı kullanmak için tarayıcınızda JavaScript'in açık olması gerekir.</p></noscript>
  </div>
</section>

<section class="about-section">
  <div class="section-inner">
    <div class="post-body">
      <h2 class="post-h2">Nasıl kullanılır?</h2>
      <ol>
        <li><strong>Duyguyu seçin:</strong> mekânın vermesini istediğiniz his.</li>
        <li><strong>Alt başlığa inin:</strong> her duygu, tonları daha dar bir karaktere göre ayırır.</li>
        <li><strong>Tonu seçin:</strong> seçiminiz sayfa adresinde tutulur; bağlantıyı paylaştığınızda aynı ton açılır.</li>
      </ol>
      <p>Bütün duyguları tek bakışta görmek için <strong>"Çarkın tamamını gör"</strong> görünümünü kullanabilirsiniz.</p>
    </div>
    <p class="post-note">Renkler ekran ayarlarına göre farklı görünebilir; yaklaşık referans içindir.</p>
  </div>
</section>
<style>""" + DC_CSS + """</style>
<script>""" + DC_JS + """</script>
""" + ilgili("blog/valresa-renk-trendleri-2026-2027.html", "blog/renk-farki-ve-renk-kiyaslama.html", "blog/mobilyada-eskitme-ve-patina.html") + cta("Kartela ve numune", "Projeniz için tonları birlikte seçelim")
POSTS.append(p)

# 6) CNC yüzeylerde köşe kapatma
p = dict(yol="blog/cnc-kose-kapatma-astar.html", etiket="Ürün Teknolojisi",
         baslik="CNC İşlemeli MDF'de Köşe Kapatma: Astar Kenarlardan Neden Çekilir?",
         h1="CNC işlemeli MDF yüzeylerde astar neden köşeleri kapatmıyor?",
         lead="Derin kanallı ve profil geçişli CNC kapaklarda düz yüzey ilk astarda kapanırken köşeler açık kalabiliyor. Sebebi çoğu zaman astarın yetersizliği değil, frezenin MDF'nin iç yapısını açması. Köşede ne olduğunu ve ikinci astar turunu nasıl gereksiz kıldığımızı anlatıyoruz.",
         ozet="CNC kanal kenarları ve profil geçişleri ilk astarda neden kapanmaz, ikinci astar turu nasıl ortadan kalkar?",
         desc="CNC işlemeli MDF'de köşe kapatma sorunu: freze, MDF'nin düşük yoğunluklu göbeğini açar ve astar oraya çeker. Yüksek katı maddeli, tiksotropik astarlarla köşelere ikinci astar turuna gerek kalmaz.",
         tarih_iso="2026-11-06", tarih="6 Kasım 2026",
         hero="/img/blog/cnc-kose-kapatma-astar.jpg?v=2", hero_wh=(1400, 722),
         hero_alt="Beyaz astarlı CNC işlemeli MDF dolap kapağı; düz yüzey düzgün, frezelenen profilde astar incelmiş ve MDF göbeği seçiliyor",
         og="/img/blog/cnc-kose-kapatma-astar-og.jpg?v=2")
p["govde"] = bas(p) + f"""
<section class="about-section" style="border-top:none; padding-top:12px;">
  <div class="section-inner">
    <figure class="post-hero"><img src="{p['hero']}" alt="{p['hero_alt']}" width="1400" height="722" fetchpriority="high"><figcaption class="post-figcap">Freze, MDF'nin gözenekli göbeğini açar; düz yüzeyde tam kalan astar profilde incelir.</figcaption></figure>
    <div class="post-body" style="margin-top:40px;">
      <p>CNC işlemeli kapaklar ve dekoratif MDF paneller mobilya tasarımında giderek daha fazla tercih ediliyor. Derin kanallar, ince çizgiler ve farklı profiller tasarıma değer katıyor — ama boyama sürecinde bu detayların tamamında aynı yüzey kalitesini tutturmak ayrı bir iş hâline geliyor. Köşelerin ve kenarların astarla yeterince kapanmaması, üretimde ek işlem gerektiren sorunların başında geliyor.</p>

      <h2 class="post-h2">Düz yüzey hazır, köşeler için iş devam ediyor</h2>
      <p>Astar uygulamasının ardından geniş alanlarda istenen dolgunluk elde edilir; buna karşılık kanal kenarlarında ve profil geçişlerinde açıklıklar kalabilir. Bu bölgeleri kapatmak için parçaya yeniden astar uygulanması, tekrar kurumaya bırakılması ve yeniden zımparalanması gerekir.</p>
      <p>Sonuç, üretim planını doğrudan etkiler: <strong>küçük bir köşe detayı, parçanın tamamının son kat aşamasına geçmesini geciktirir.</strong> Üstelik her ek tur yalnızca malzeme tüketimi demek değildir — uygulama, bekleme, zımpara ve kontrol adımlarının hepsi yeniden yaşanır.</p>

      <h2 class="post-h2">Köşede ne oluyor? Frezelenmiş yüzey, düz yüzeyle aynı malzeme değildir</h2>
      <p>Sorunun kaynağı genellikle astarın kalitesi değil, MDF'nin kendi yapısıdır. MDF preslenirken yüzeyde <strong>yoğunluğu yüksek, sıkışmış bir kabuk</strong> oluşur; levhanın göbeği ise bu kabuğa göre <strong>daha düşük yoğunluklu ve daha gözeneklidir</strong>.</p>
      <p>Düz yüzeyde astar bu kapalı kabuğun üstünde durur ve olduğu gibi film oluşturur. Freze bıçağı bir kanal ya da profil açtığında ise kabuk kesilir ve <strong>gözenekli göbek açığa çıkar</strong>. Bu yüzey, düz alana göre belirgin biçimde daha emicidir: uygulanan astarın bir bölümü yüzeyde film oluşturmak yerine malzemenin içine çeker. Aynı tabancadan, aynı turda, aynı gramajla çıkan astar düz alanda yeterliyken kanal kenarında yetersiz kalır.</p>
      <p>Yani köşenin açık kalması bir uygulama hatası değil, iki farklı emiciliğe sahip yüzeyin aynı anda boyanmasının doğal sonucudur.</p>
      <figure class="post-ek"><img src="/img/blog/cnc-kose-kapatma-astar-sema.jpg" alt="MDF kesiti şeması: düz yüzeyde astar filmi tam kalınlıkta kalır, frezelenen kanalda göbek astarı emer ve film incelir" width="1400" height="722" loading="lazy"><figcaption class="post-figcap">Şematik kesit: düz yüzeyde sıkışmış kabuk astarı emmez, film tam kalınlıkta kalır. Frezelenen bölgede gözenekli göbek açığa çıkar ve astarı içine çeker; yüzeyde kalan film incelir.</figcaption></figure>

      <h2 class="post-h2">Daha fazla astar atmak neden çözüm değil?</h2>
      <p>Akla gelen ilk çözüm, köşeleri kapatmak için tüm yüzeye daha fazla astar yüklemektir. Ancak fazla astar <strong>kanallarda birikir ve CNC deseninin belirginliğini azaltır</strong>. Tasarıma değer katması için açılan ince çizgiler yumuşar, derin kanalların keskinliği kaybolur.</p>
      <p>Bunun yanında bir risk daha vardır: kanallarda biriken <strong>kalın katmanlı astar, çatlama ihtimali artan bir film</strong> oluşturur. Yani fazla astar yalnız deseni köreltmekle kalmaz, filmin kendi dayanımını da zayıflatabilir.</p>
      <p>Böylece üretici, köşeleri açık bırakmak ile deseni köreltmek arasında sıkışır: ya köşeler açık kalır ve ikinci tura girilir, ya da desen körelir. İhtiyaç duyulan şey, <strong>detayları korurken köşelerde de yeterli kapatmayı sağlayan</strong> bir astardır.</p>

      <h2 class="post-h2">Köşe kapatma performansı geliştirilmiş astarlar</h2>
      <p>İBAVALRESA olarak, köşe kapatma performansı geliştirilmiş astarlarımızı tam da bu ihtiyaç için sunuyoruz. Bu ürünlerde iki özellik birlikte çalışır:</p>
      <ul>
        <li><strong>Yüksek katı madde oranı</strong> — aynı ıslak film içinde daha fazla katı madde bulunur, dolayısıyla bir bölümü göbeğe çektikten sonra bile yüzeyde yeterli kuru film kalır.</li>
        <li><strong>Tiksotropik yapı</strong> — astar tabancadan çıkarken akıcıdır, yüzeye oturduktan sonra kıvamını geri kazanır. Böylece kanal kenarında aşağı doğru akmaz, bulunduğu yerde durur.</li>
      </ul>
      <p>Bu ikisi bir arada, köşelerde ve profil geçişlerinde düz alanla <strong>dengeli bir kapatma</strong> sağlar — kanalları doldurup deseni köreltmeden.</p>

      <h2 class="post-h2">Üretimde ne değişiyor?</h2>
      <p>Doğru uygulama koşullarında elde edilen bu performansın pratik karşılığı şudur: <strong>zımpara aşamasından sonra, parçayı son kata hazırlamak için CNC köşe bölgelerine yeniden astar uygulamaya gerek kalmaz.</strong> Bunun üretim akışındaki yansımaları:</p>
      <ul>
        <li><strong>Daha az ilave uygulama</strong> — köşelerdeki açıklıkları gidermek için parçaya geri dönme ihtiyacı azalır.</li>
        <li><strong>Daha az ek işçilik</strong> — ilave astara bağlı zımpara ve bölgesel düzeltme işlemleri azalır.</li>
        <li><strong>Daha verimli malzeme kullanımı</strong> — yalnızca köşeleri kapatmak için tüm yüzeye fazladan astar yükleme ihtiyacı sınırlanır.</li>
        <li><strong>Öngörülebilir akış</strong> — parçalar hattı tek turda terk ettiği için son kat planlaması tahmin edilebilir hâle gelir.</li>
      </ul>
      <p>Bu astarlar <a href="https://www.ibavet.com.tr/urunkatalogu/" target="_blank" rel="noopener">İbavet ürün kataloğundaki astar grupları</a> içinde yer alıyor.</p>

      <p class="post-note">Köşe kapatma performansı, astarın yanı sıra uygulama koşullarına da bağlıdır: freze sonrası zımpara kademesi, ortam sıcaklığı ve nem, gramaj ve katlar arası bekleme süresi sonucu doğrudan etkiler. Üretiminizdeki CNC desenlerine ve uygulama koşullarınıza uygun astar seçimi için teknik ekibimizle birlikte çalışın.</p>
    </div>
  </div>
</section>
""" + ilgili("blog/ortuculuk-ve-cnc-dip-gosterme.html", "blog/zimpara-sorunlari.html", "blog/boyada-catlama.html") + cta("Astar seçimi ve teknik destek", "CNC desenlerinize uygun astarı birlikte belirleyelim")
POSTS.append(p)

# 5) Mobilyada UV uygulaması — 2026-12-08 ekibin "uv.docx" revizyonu uygulandı (başlık, giriş, gramaj, flash-off, lamba, zımpara, CNC, ortam).
p = dict(yol="blog/mobilyada-uv-boya-uygulamasi.html", etiket="Uygulama Rehberi",
         baslik="Mobilya Üretiminde Sprey UV Boya ve Vernik Uygularken Nelere Dikkat Edilmeli?",
         h1="Mobilya üretiminde sprey UV boya ve vernik uygularken nelere dikkat edilmeli?",
         lead="Sprey UV boya ve vernikler, UV ışığı altında saniyeler içinde kürlenerek panellerin bir sonraki işleme daha kısa sürede geçmesine olanak tanır. Bu hız avantajından yararlanırken yüzey kalitesini korumak için uygulama gramajı, flash-off süresi ve UV dozu hat hızına uygun olmalıdır. Ar-Ge ve saha ekibimizin uygulama notlarında öne çıkan noktaları, panelin hat üzerinde izlediği sırayla ele alalım.",
         ozet="Uygulama gramajı, flash-off süresi, lamba seçimi, katlar arası zımpara, kürlenme ve yapışma kontrolü: sprey UV hattında sonucu belirleyen noktalar.",
         desc="Mobilya üretiminde sprey UV boya ve vernik uygulaması: g/m² gramaj ölçümü ve robot ayarları, flash-off süresi, galyum ve cıva lamba seçimi, UV dozu, katlar arası zımpara, kürlenme ve yapışma kontrolü, derin CNC yüzeyler ve PÜ üzerine UV.",
         tarih_iso="2026-11-05", tarih="5 Kasım 2026", guncel_iso="2026-12-08", guncel="8 Aralık 2026",
         hero="/img/blog/mobilyada-uv-boya-uygulamasi.jpg", hero_wh=(1400, 722),
         hero_alt="UV kürlenme tünelinde lambaların altından geçen konveyör hattı",
         og="/img/blog/mobilyada-uv-boya-uygulamasi-og.jpg")
p["govde"] = bas(p) + f"""
<section class="about-section" style="border-top:none; padding-top:12px;">
  <div class="section-inner">
    <figure class="post-hero"><img src="{p['hero']}" alt="{p['hero_alt']}" width="1400" height="722" fetchpriority="high"><figcaption class="post-figcap">UV kürlenme tüneli: film, lambaların altından geçerken saniyeler içinde kürlenir.</figcaption></figure>
    <div class="post-body" style="margin-top:40px;">
      <p>Sprey kabininden düzgün bir yüzeyle çıkan panel, UV tünelinden çıktığında neden kabarcıklı görünebilir? Bazen cevap, panelin lambaya ulaşmadan önce geçirdiği birkaç dakikada saklıdır. Boya içindeki solventin uzaklaşması için yeterli süre kalmadığında, yüzeydeki sorun ancak kürlenme sonrasında görünür hâle gelebilir.</p>

      <h2 class="post-h2">Sprey kabininde ilk kontrol: Yüzeye ne kadar boya bırakıyoruz?</h2>
      <p>Robotun tabanca açısını değiştirdiğinizde, yüzeye ulaşan boya miktarı da değişebilir. İki panel kabin çıkışında birbirine çok benzer görünse bile üzerlerindeki film kalınlığı farklı olabilir. Bu nedenle <strong>her denemede uygulama miktarını g/m² olarak ölçmek</strong>, yapılan ayarın sonucunu görmenin en pratik yoludur.</p>
      <ul>
        <li><strong>Püskürtme deseni:</strong> robot kollarının deseni mümkün olduğunca <strong>X şeklinde</strong> ayarlanmalıdır; bu, yüzeye bırakılan boyanın daha eşit dağılmasını sağlar.</li>
        <li><strong>Tabanca açısı:</strong> tabanca açısı ve püskürtme desenindeki değişiklikler, boyanın yüzeye dağılımını etkiler. Ayar değişikliğinden sonra uygulama miktarı yeniden ölçülmelidir.</li>
        <li><strong>CNC işlenmiş yüzeyler:</strong> düz panelde doğru olan robot açısı, profilli bir yüzeyde doğru olmayabilir. Robot açıları parçanın geometrisine göre revize edilmelidir.</li>
      </ul>
      <p>Ölçtüğünüz gramaj hedeften sapıyorsa uygulama viskozitesini, tabanca memesini, boya debisini ve atomizasyon basıncını kontrol edin. Denemede kullandığınız ayarları ölçülen gramajla birlikte kaydetmek, aynı sonucu sonraki üretimde tekrarlamayı kolaylaştırır.</p>

      <h2 class="post-h2">Panel UV tüneline girmeden önce neden beklemeli?</h2>
      <p>Solvent içeren sprey UV ürünlerde, uygulama ile kürlenme arasında solventin filmden uzaklaşması için bir bekleme süresi bırakılır. <strong>Flash-off</strong> olarak adlandırılan bu aşama kısa kaldığında kürlenme yüzeyi hızla kapatır ve altta kalan solvent çıkış yolu bulamaz. Sonuç yüzeyde görülür:</p>
      <ul>
        <li><strong>Kaynama</strong></li>
        <li><strong>Köpüklenme</strong></li>
        <li>Ve bunlara bağlı diğer <strong>yüzey hataları</strong></li>
      </ul>
      <p>Saha denemelerimizde ele aldığımız uygulamalar için <strong>en az 5–6 dakika</strong> bekleme öneriyoruz. Kendi hattınızda bu süreyi belirlerken ürünün teknik bilgi föyünü (TDS), uygulama gramajını ve kurutma koşullarını dikkate alın.</p>
      <p>Aynı hatta konveyör hızlandıkça flash-off süresi kısalır. Yüzeyde kaynama görülürse ilk kontrollerden biri, panelin bu bölümde kaç dakika kaldığını ölçmektir.</p>

      <h2 class="post-h2">Hangi lamba ne işe yarar?</h2>
      <p>UV kürlenmede lamba tipi, ışığın hangi dalga boyunda yoğunlaştığını belirler; bu da filmin hangi derinlikte kürlendiğini değiştirir.</p>
      <ul>
        <li><strong>Galyum lambası:</strong> pigmentli ve opak sistemlerde <strong>derin kürlenmeyi</strong> artırır. Pigment ışığı emdiği için, opak bir filmde alt katmanlara ulaşmak en zor kısımdır.</li>
        <li><strong>Cıva lambası:</strong> şeffaf verniklerde <strong>yüzey kürlenmesinde</strong> daha etkilidir.</li>
        <li><strong>TL lambalar:</strong> yalnızca mat ürün uygulamalarında kullanılması tavsiye edilir.</li>
      </ul>
      <p>Buradan çıkan sıralama şudur: <strong>opak sistemlerde önce galyum, ardından cıva lambası</strong> kullanılmalıdır — önce derinlik, sonra yüzey. <strong>Şeffaf sistemlerde</strong> ise çoğu uygulamada yalnızca cıva lambası yeterlidir.</p>
      <p>Aynı ürün ve bant hızıyla çalışırken zaman içinde kürlenme sorunu görülüyorsa lambaların performansı ve reflektörlerin temizliği kontrol edilmelidir. Panelin aldığı <strong>UV dozunu</strong> uygun bir radyometreyle ölçmek ve sonucu ürün için doğrulanmış değerle karşılaştırmak, sorunun kaynağını belirlemeye yardımcı olur.</p>

      <h2 class="post-h2">Katlar arası zımpara atlanabilir mi?</h2>
      <p>Ele aldığımız sprey UV astar ve dolgu sistemlerinde <strong>katlar arasında P400 zımpara öneriyoruz.</strong> Ara zımpara yapılmadan uygulanan ikinci kat, katlar arası <strong>yapışma performansını</strong> önemli ölçüde düşürür. Kürlenmiş UV filmin yüzeyi, üzerine gelen katın tutunabileceği bir doku sunmaz; zımpara bu dokuyu oluşturur.</p>
      <p>Zımparanın ne zaman yapılacağı konusunda ise esneklik vardır: <strong>UV astar ve dolgu ürünlerinin zımparalanabilirliği zamanla önemli ölçüde değişmez.</strong> Uygulamadan bir saat sonra ve ertesi gün gerçekleştirilen zımpara işlemleri arasında performans açısından belirgin bir fark olması beklenmemektedir. Bu durum, zımpara işleminin üretim hattının iş akışına göre esnek bir şekilde planlanabilmesine olanak sağlamaktadır.</p>

      <h2 class="post-h2">Hat çıkışında kürlenme ve yapışma nasıl değerlendirilir?</h2>
      <p>İki basit kontrol, hattan çıkan panelde çoğu sorunu erken yakalar:</p>
      <ul>
        <li><strong>Kürlenme kontrolü:</strong> kürlenme sonrası yüzey hafifçe tırnakla kontrol edilir. Yüzeyde <strong>parlama veya iz oluşuyorsa kürlenme yetersiz</strong> olabilir. Bu durumda panel tekrar UV lambalarından geçirilebilir.</li>
        <li><strong>Yapışma kontrolü:</strong> yapışma testi <strong>panel soğuduktan sonra</strong> yapılmalıdır. Kürlenme tünelinden yeni çıkmış sıcak panelde yapılan test yanıltıcı sonuç verir — sıcakken zayıf görünen bir yapışma, panel soğuduğunda normale dönebilir.</li>
      </ul>

      <h2 class="post-h2">Hangi yüzeylerde ek kontrol gerekir?</h2>
      <p>Standart düz panel dışındaki üç durum ayrı bir yaklaşım ister.</p>
      <p><strong>Derin CNC bölgeleri.</strong> Oyuk ve derin profillerde kanal içinde yer yer boya birikebilir; bu da tam UV kürlenmesini zorlaştırır. Derin CNC kanalları ve profilli yüzeylerde UV ışığı her bölgeye eşit ulaşmayabilir. Bu tür uygulamalarda seçtiğiniz sprey UV ürünün <strong>dual kürlenme uygunluğunu</strong> kontrol etmek ve gerekiyorsa kullanılacak sertleştiriciyi ve karışım oranını belirlemek için ürünün teknik bilgi föyüne (TDS) başvurun.</p>
      <p><strong>PÜ üzerine UV son kat.</strong> Poliüretan boya üzerine UV son kat uygulanabilir; ancak bunun için PÜ boyanın <strong>tamamen kürlenmiş</strong> olması gerekir. Tavsiye edilen bekleme süresi <strong>en az 24 saattir</strong>. Kürlenmesini tamamlamamış bir PÜ katman üzerine UV uygulamak, alttaki filmin çözücü ve ısı etkisiyle hareket etmesine yol açar.</p>
      <p><strong>Renklendirilmiş yüzeyler.</strong> Valtinte gibi renklendiricilerle renklendirilmiş yüzeyler üzerine UV ürün uygulanması, yapışma performansını olumsuz etkileyebilir. Bunun nedeni genellikle pigmentlerin kendisi değil, <strong>UV kürlenme mekanizmasının yüzey üzerindeki etkisidir</strong>. Özellikle <strong>kırmızı pigment</strong> içeren renklerde, kürlenme öncesi ve sonrası renk farkı daha belirgin görülebilir. Bu nedenle renk değerlendirmesi mutlaka <strong>UV kürlenmesi tamamlandıktan ve panel soğuduktan sonra</strong> yapılmalıdır; kürlenmemiş yaş film üzerinden verilen renk onayı yanıltır.</p>

      <h2 class="post-h2">Son kontrol uygulama ortamında</h2>
      <p>Hat çalışırken yapılan bir süpürme işlemi bile havalanan tozun henüz kürlenmemiş yüzeye taşınmasına neden olabilir. Boyaya yerleşen bir toz tanesi, panel tünelden çıktığında zımpara ve yeniden uygulama gerektiren bir kusura dönüşebilir. Toz oluşturan işleri uygulama saatlerinin dışında planlamak, bu riski azaltmanın basit bir yoludur.</p>
      <p class="post-note">Bu notlar genel uygulama prensipleridir; hat konfigürasyonu, lamba gücü, panel geometrisi ve kullanılan ürüne göre değerler değişir. Kendi hattınız için doğru parametreleri belirlemek üzere <a href="/arge.html">Ar-Ge</a> ve teknik ekibimizle birlikte deneme yapabilirsiniz.</p>
    </div>
  </div>
</section>
""" + ilgili("blog/zimpara-sorunlari.html", "blog/boyada-soyulma-yapismama.html", "blog/renk-farki-ve-renk-kiyaslama.html") + cta("Hat denemesi ve teknik destek", "UV hattınızın parametrelerini birlikte optimize edelim")
POSTS.append(p)

# 4) Multi surface son kat
p = dict(yol="blog/multi-surface-son-kat-boya.html", etiket="Ürün Teknolojisi",
         baslik="Multi Surface Son Kat: Ahşap, Metal, Alüminyum ve Plastiğe Tek Sistem",
         h1="Çok yüzeyli (multi surface) son kat boya nedir, hangi malzemelerde kullanılır?",
         lead="Valresa'nın akrilik multi surface son kat boyaları; ahşap, metal, alüminyum ve plastik yüzeylerde aynı ürünle çalışabilmek için geliştirildi. İç ve dış mekânda kullanılabilen bu sistemin ne yaptığını, nerede işe yaradığını ve nasıl uygulandığını anlatıyoruz.",
         ozet="Tek son kat ile ahşap, metal, alüminyum ve plastik: çok yüzeyli akrilik sistem ne zaman avantaj sağlar, nasıl uygulanır?",
         desc="Valresa multi surface akrilik son kat boya: ahşap, metal, alüminyum ve plastik yüzeylerde yüksek örtücülük, sararmaya karşı direnç ve dış mekân dayanımı. Tabanca, airmix, fırça ve rulo ile uygulanır.",
         tarih_iso="2026-11-03", tarih="3 Kasım 2026",
         hero="/img/blog/multi-surface-son-kat-boya.jpg", hero_wh=(1400, 722),
         hero_alt="Plastik, ahşap, metal ve alüminyum sandalyeler aynı multi surface son kat boyayla boyanmış",
         og="/img/blog/multi-surface-son-kat-boya-og.jpg")
p["govde"] = bas(p) + f"""
<section class="about-section" style="border-top:none; padding-top:12px;">
  <div class="section-inner">
    <figure class="post-hero"><img src="{p['hero']}" alt="{p['hero_alt']}" width="1400" height="722" fetchpriority="high"><figcaption class="post-figcap">Fuar sunumumuzdan: plastik, ahşap, metal ve alüminyum sandalyeler aynı multi surface son katla boyandı.</figcaption></figure>
    <div class="post-body" style="margin-top:40px;">
      <h2 class="post-h2">Çok yüzeyli son kat ne demek?</h2>
      <p>Boyada alışılmış düzen, her malzemenin kendi sistemini istemesidir: ahşaba bir astar, metale başka bir astar, alüminyuma ayrı bir tutunma primeri, plastiğe bir başkası. Bir mobilya ya da mekân birden fazla malzemeden oluştuğunda bu düzen hızla büyür — <strong>birkaç farklı ürün, birkaç farklı stok kalemi ve her malzemede ayrı bir uygulama prosedürü</strong>.</p>
      <p>Çok yüzeyli (multi surface) son kat bu noktada devreye girer. Temel vaadi tek cümleyle şudur: <strong>farklı türde alt zeminlere tutunabilen tek bir son kat</strong>. Fuarda yaptığımız sunumda bunu dört sandalye üzerinden gösterdik — plastik, ahşap, metal ve alüminyum. Dördü de aynı son katla boyandı; sonuçta malzemeler değil, ortak bir yüzey görünüyor.</p>

      <h2 class="post-h2">Hangi yüzeylerde kullanılıyor?</h2>
      <p>Ürün, farklı türdeki alt zeminlere tutunacak şekilde formüle edilmiştir. Uygulamada en sık karşılaşılan malzemeler:</p>
      <ul>
        <li><strong>Ahşap ve ahşap esaslı paneller</strong></li>
        <li><strong>Metal</strong> — demir ve çelik aksam</li>
        <li><strong>Alüminyum</strong></li>
        <li><strong>Plastik</strong></li>
      </ul>
      <p>Bu, özellikle karma malzemeli ürünlerde fark yaratır: ahşap oturma yüzeyi ile metal ayakların aynı tonda olması gereken bir sandalye, alüminyum çerçeveli ahşap bir panel ya da plastik ve metal parçaların bir arada bulunduğu bir mobilya grubunda renk ve parlaklık bütünlüğü tek üründen gelir.</p>

      <h2 class="post-h2">İç mekânda da dış mekânda da kullanılabilir mi?</h2>
      <p>Evet; ürün hem iç hem dış mekân uygulamaları için tanımlanmıştır. Dış mekânda belirleyici olan iki özellik şunlardır:</p>
      <ul>
        <li><strong>Sararmaya karşı direnç:</strong> özellikle beyaz ve açık tonlarda, zamanla oluşan sarı kaymayı geciktirir. Açık renkli dış mekân mobilyasında rengin ilk günkü gibi kalması büyük ölçüde bu özelliğe bağlıdır.</li>
        <li><strong>Dış ortam dayanımı:</strong> güneş, nem ve sıcaklık değişimlerine açık yüzeylerde kullanım için formüle edilmiştir.</li>
      </ul>
      <p>Teknik föyde öne çıkan kullanım alanları bahçe mobilyası, panjur ve jaluziler ile dış mekân metal kapılardır. İç mekânda ise malzeme karışımının yoğun olduğu her mobilya ve doğrama uygulaması için uygundur.</p>

      <h2 class="post-h2">Renk nasıl elde ediliyor?</h2>
      <p>Sistemin çıkış noktası, <strong>beyaz mat baz son kat</strong>tır; bu ürün doğrudan kullanılabildiği gibi, renklendirilmiş son katların hazırlanmasında <strong>baz</strong> olarak da kullanılır. Yüksek örtücülüğü sayesinde koyu ya da alacalı zeminlerde daha az katla kapatma sağlar — karma malzemeli bir üründe farklı alt zeminlerin aynı tonda görünmesi için bu önemlidir.</p>
      <p>İstenen renk, standart kartela referanslarıyla hazırlanabilir. Renk kodları ve kartelalar için <a href="/renk-paleti.html">Renk Paleti</a> sayfamıza, partiden partiye renk tutarlılığının nasıl sağlandığı için <a href="/renk-makinesi.html">renk makinesi</a> sistemlerimize bakabilirsiniz.</p>

      <h2 class="post-h2">Nasıl uygulanır?</h2>
      <p>Ürün iki bileşenlidir. İBAVALRESA olarak kendi teknik föyümüzü hazırladık; karışım <strong>190069 kodlu sertleştirici ile 6+1 oranında</strong> yapılır. Uygulama yöntemi atölyeye göre seçilebilir:</p>
      <ul>
        <li><strong>Tabanca</strong> ile püskürtme</li>
        <li><strong>Airmix / mikser</strong> ile seri uygulama</li>
        <li><strong>Fırça ve rulo</strong> ile el uygulaması</li>
      </ul>
      <p>Fırça ve rulonun da seçenek olması, sahada yerinde yapılan işlerde ya da küçük partilerde tabanca kurulumuna gerek bırakmaz.</p>
      <p>İncelticiyi ortam koşuluna göre seçmek sonucu doğrudan etkiler:</p>
      <ol>
        <li><strong>Standart koşullarda</strong> 510102 kodlu inceltici kullanılır.</li>
        <li><strong>Yaz aylarında ve fırça uygulamasında</strong> yavaş inceltici tercih edilir; yüzeyin işlenebilir kaldığı süreyi uzatır.</li>
        <li><strong>Yüksek sıcaklık veya yüksek nemde</strong> 540414 kullanılır. Bu inceltici <em>anti-blushing</em> özelliğiyle, nemli havada filmin içinde oluşan sisli-beyazımsı görünümü (blushing) engeller.</li>
      </ol>
      <p class="post-note">Çok yüzeyli bir son kat, yüzey hazırlığını ortadan kaldırmaz: her malzeme kendi temizlik, yağ alma ve zımpara gereksinimiyle gelir — özellikle alüminyum ve plastikte. Projenizdeki malzemeler için doğru hazırlık ve sistem kurgusunu teknik föy ve teknik ekibimizle birlikte netleştirin.</p>
    </div>
  </div>
</section>
""" + ilgili("blog/boyada-soyulma-yapismama.html", "blog/hangi-tiner-ne-zaman.html", "blog/beyaz-boya-ve-vernikte-sararma.html") + cta("Numune ve teknik destek", "Projenizdeki yüzeyler için doğru sistemi birlikte seçelim")
POSTS.append(p)

# 3) Yanma geciktirici sistem — Yangın Güvenliği kategorisinin ana yazısı (2026-12-17'de yeniden düzenlendi)
p = dict(yol="blog/yanma-geciktirici-ahsap-boya-vernik.html", etiket="Yangın Güvenliği",
         baslik="Yanma Geciktirici Mobilya Boya ve Vernikleri",
         h1="Yanma geciktirici mobilya boya ve vernikleri nedir, nasıl çalışır?",
         lead="Yanma geciktirici boya ve vernikler ahşabı yanmaz yapmaz; alevin yüzeyde yayılmasını, açığa çıkan ısıyı ve dumanı sınırlar. Bu yazıda ne yaptıklarını, ürünlerimizi ve yangın sınıflarını, uygulamada dikkat edilecekleri tek yerde topladık.",
         ozet="Ahşapta alevin yayılmasını sınırlayan yanma geciktirici sistemlerimiz: ne yapar, neyi vaat etmez, hangi ürün hangi yangın sınıfında?",
         desc="Yanma geciktirici boya ve vernik nedir, ne yapar? Valresa ve Esfera yanma geciktirici ürünleri, EN 13501-1 yangın sınıfları, gramaj ve uygulama notları.",
         tarih_iso="2026-11-01", tarih="1 Kasım 2026", guncel_iso="2026-12-17", guncel="17 Aralık 2026",
         hero="/img/blog/yanma-geciktirici-ahsap-boya-vernik.jpg?v=2", hero_wh=(1400, 722),
         hero_alt="Test kabininde dikey asılı verniklenmiş meşe numuneye açılı brülörle küçük alev uygulanıyor",
         og="/img/blog/yanma-geciktirici-ahsap-boya-vernik-og.jpg?v=2",
         sss=[("Yanma geciktirici vernik ahşabı yanmaz yapar mı?",
               "Hayır. Ahşap yanıcı bir malzemedir. Yanma geciktirici kaplama alevin yayılma hızını, açığa çıkan ısıyı ve dumanı sınırlar. Ahşap kaplamada ulaşılabilen en üst sınıf duvar ve tavanda B, zeminde Bfl'dir; yanmaz malzemeler A1 ve A2 sınıfındadır."),
              ("Yangın sınıfı ürüne mi verilir, uygulamaya mı?",
               "Sınıf, ürünün belirli bir plaka üzerinde belirli kat sayısı ve gramajla uygulandığı sisteme verilir. Plaka türü, kalınlığı, kat sayısı ya da gramaj değişirse belgedeki sonuç o uygulama için geçerli olmayabilir."),
              ("Projem için hangi ürünü seçmeliyim?",
               "Seçimi şartnamede istenen sınıf, yüzeyin yeri (duvar ve tavan, zemin ya da dış doğrama), istenen görünüm (şeffaf ya da beyaz) ve kullanılacak plaka belirler. Bu bilgilerle teknik ekibimiz ya da bayimiz uygun sistemi ve belgesini birlikte belirler."),
              ("Yangın sınıfı belgesini nereden alabilirim?",
               "Sınıflandırma raporu ve test raporları için bizimle ya da yetkili bayimizle iletişime geçebilirsiniz. Belgeyi şartnameyle karşılaştırırken sınıfın yanında plaka, kat sayısı ve gramaj bilgilerine de bakılmalıdır.")])
p["govde"] = bas(p) + f"""
<section class="about-section" style="border-top:none; padding-top:12px;">
  <div class="section-inner">
    <figure class="post-hero"><img src="{p['hero']}" alt="{p['hero_alt']}" width="1400" height="722" fetchpriority="high"><figcaption class="post-figcap">Yanma davranışı, kontrollü alev uygulanan test kabinlerinde ölçülür.</figcaption></figure>
    <div class="post-body" style="margin-top:40px;">
      <h2 class="post-h2">Yanma geciktirici kaplama ne yapar?</h2>
      <p>Ahşap yanıcı bir malzemedir ve hiçbir kaplama bunu değiştirmez. Yanma geciktirici bir sistemin işi, ahşabı yanmaz hâle getirmek değil, <strong>alevin yüzeyde yayılma hızını düşürmektir</strong>. Bir yangında en kritik şey ilk dakikalardır; bu dakikalar tahliye için kazanılan zamandır. Yanma geciktirici kaplamanın sağladığı asıl fayda budur.</p>
      <p>Bu etki Avrupa'da <strong>EN 13501-1</strong> standardına göre ölçülür ve <a href="/blog/b-s1-d0-yangina-tepki-sinifi-nedir.html">B-s1,d0</a> gibi bir yangına tepki sınıfıyla ifade edilir. Sınıf üç şeyi birlikte anlatır:</p>
      <ul>
        <li><strong>Harf (A1–F):</strong> malzemenin yangına ne kadar katkı yaptığı, alevin ne hızla büyüdüğü.</li>
        <li><strong>s1, s2, s3:</strong> ne kadar duman çıktığı.</li>
        <li><strong>d0, d1, d2:</strong> yanan damla düşüp düşmediği. Yanan damlacıklar yangını alt yüzeylere ve komşu malzemelere taşır; d0 hiç yanan damla olmadığını gösterir.</li>
      </ul>
      <p>Yangına tepki sınıfı, bir duvarın ya da kapının yangına "kaç dakika" dayandığını göstermez; o, <a href="/blog/yangina-tepki-yangin-dayanimi-farki.html">yangın dayanımı</a> denen ayrı bir sınıflandırmadır.</p>

      <h2 class="post-h2">Hangi ürün, hangi yangın sınıfında?</h2>
      <p>Yanma geciktirici ürünlerimiz iki ailede toplanır: <strong>Valresa</strong> akrilik esaslı sistemler ve <strong>Esfera</strong> su bazlı vernikler. Sınıf, ürünün tek başına değil, aşağıdaki plaka ve gramajla birlikte uygulandığı sisteme aittir.</p>
      <table>
        <thead><tr><th>Ürün</th><th>Nerede</th><th>Sınıf (EN 13501-1)</th><th>Sistem ve gramaj</th></tr></thead>
        <tbody>
          <tr><td><strong>Valresa</strong> Akr. Yanma Geciktirici Dolgu Vernik + Mat Vernik (100040 + 130140)</td><td>Şeffaf duvar ve tavan kaplaması, ahşap plaka</td><td>B-s2,d0 — sınıflandırıldı</td><td>Dolgu 130 g/m² + son kat 120 g/m²</td></tr>
          <tr><td><strong>Valresa</strong> Akr. Yanma Geciktirici Astar Beyaz + Mat Beyaz (150040 + 170140)</td><td>Beyaz bitiş, yanmaz MDF</td><td>B-s1,d0 sınır değerleri içinde ölçüldü</td><td>Astar 150 g/m² + son kat 120 g/m²</td></tr>
          <tr><td><strong>Valresa</strong> Akr. Ahşap İçin Yanma Geciktirici (100050)</td><td>Şeffaf, ahşap ve ahşap esaslı plaka (yoğunluk ≥ 510 kg/m³)</td><td>B-s1,d0 sınır değerleri içinde ölçüldü</td><td>3 kat + son kat</td></tr>
          <tr><td><strong>Esfera</strong> İç Yanma Geciktirici Mat Vernik (270098)</td><td>Su bazlı şeffaf, yanmaz MDF</td><td>B-s1,d0 — teknik föye göre belgeli</td><td>Astar ve son kat aynı ürün, 2 × 100 g/m²</td></tr>
          <tr><td><strong>Esfera</strong> İç Cephe Premium Özel Mat Vernik (700600)</td><td>Parke ve zemin, yanmaz MDF üzerinde</td><td>Bfl-s1 — sınıflandırıldı</td><td>3 kat: 80 + 100 + 100 g/m²</td></tr>
          <tr><td><strong>Esfera</strong> Dış Cephe Yanma Geciktirici Mat Vernik (700298)</td><td>Dış cephe; kapı, pencere, dış doğrama</td><td>C-s2,d0 — teknik föye göre belgeli</td><td>Astar + 2 kat</td></tr>
        </tbody>
      </table>
      <p>Tablodaki üç ifade bilerek farklıdır. <strong>"Sınıflandırıldı"</strong>, sistem için EN 13501-1'e göre bir sınıflandırma raporu olduğunu gösterir. <strong>"Sınır değerleri içinde ölçüldü"</strong>, test sonuçlarının o sınıfın sınırları içinde kaldığını gösterir. <strong>"Teknik föye göre belgeli"</strong>, bilginin ürünün teknik bilgi föyünde yer aldığını gösterir. Şartname bir sınıf istiyorsa, hangi belgenin gerektiğini <a href="/blog/yangin-sinifi-belge-kontrol-listesi.html">belge kontrol listesi</a> yazımızda anlattık.</p>

      <h2 class="post-h2">Valresa akrilik sistem: neden akrilik?</h2>
      <p>Valresa yanma geciktirici ürünlerini kategorideki yaygın alternatiflerden ayıran en belirgin özellik, <strong>akrilik esaslı</strong> olmalarıdır. Yanma geciktirici kaplamalar çoğunlukla başka kimyasal sistemler üzerine kurulur; akrilik kimyası ise düşük salınım hedefiyle birlikte çalışmayı kolaylaştırır.</p>
      <p>Pratik karşılığı şu: yangın performansı için iç mekân hava kalitesinden ödün vermek gerekmez. Okul, otel, hastane, ofis gibi insanların uzun süre bulunduğu kapalı alanlarda bu iki gereksinim çoğu zaman birlikte aranır.</p>
      <p>Akrilik esas, sistemin yangın davranışının yanında günlük kullanımdaki dayanımına da katkı sağlar: yüzey çizilmeye, ev ve ofiste kullanılan kimyasallara ve zamanla sararmaya karşı dirençlidir. Böylece yanma geciktirici sistem, yalnız güvenlik için değil, mobilya yüzeyinin uzun süre ilk görünümünü koruması için de seçilebilir.</p>
      <p>Valresa ürün grubu, bir ahşap yüzeyin baştan sona kaplanabilmesi için gereken dört katmanı içerir: <strong>dolgu</strong>, <strong>astar</strong>, <strong>vernik</strong> (10 gloss'tan 80 gloss'a kadar) ve <strong>boya</strong> (10 gloss'tan 60 gloss'a kadar). Tam mat bir yüzey de, yüksek parlak bir yüzey de aynı sistem içinde elde edilebilir. Valresa yanma geciktirici ürünlerinin tamamında karışım oranı <strong>20/1</strong>'dir.</p>

      <h2 class="post-h2">Esfera su bazlı seçenekler</h2>
      <p>Su bazlı bir sistem istenen işlerde Esfera ürünleri kullanılır: iç mekânda şeffaf yüzey için astar ve son katı aynı ürün olan <strong>270098</strong>, parke ve zemin için <strong>700600</strong>, dış cephe ahşap doğrama için <strong>700298</strong>. Bu ürünlerde karışım oranı, kat sayısı ve bekleme süreleri için ürünün teknik bilgi föyü esas alınır.</p>

      <h2 class="post-h2">Uygulamada nelere dikkat edilmeli?</h2>
      <p>Yanma geciktirici kaplamalarda performans, ürünün kendisi kadar nasıl uygulandığına bağlıdır. Normal bir boyada bir miktar sapma yalnızca görünümü etkilerken, burada doğrudan yangın davranışını etkiler.</p>
      <ol>
        <li><strong>Karışım oranını birebir tutun.</strong> Valresa ürünlerinde oran 20/1'dir; Esfera ürünlerinde teknik föydeki oran geçerlidir. Göz kararı hazırlanan karışım beklenen performansı vermez.</li>
        <li><strong>Belgedeki gramaja uyun.</strong> Yanma geciktirici etki belirli bir film kalınlığında tanımlanır; eksik uygulanan kat, sistemi belgelendiği performansın dışına çıkarır. Ayrıntılar <a href="/blog/yanma-geciktirici-vernik-gramaj.html">gramaj</a> yazımızda.</li>
        <li><strong>Sistemi bütün olarak uygulayın.</strong> Astar, dolgu ve son katın birlikte çalışması esastır; katmanlardan birini başka bir üründen seçmek sistemin bütünlüğünü bozar. <a href="/blog/yangin-sinifi-boya-degil-sistem.html">Yangın sınıfı neden sisteme aittir?</a></li>
        <li><strong>Plakayı belgeyle karşılaştırın.</strong> Belgedeki plaka türü, kalınlığı ve yoğunluğu uygulamadakiyle uyuşmalıdır. Yanmaz MDF üzerinde çalışılıyorsa <a href="/blog/yanmaz-mdf-boyama-sinif-koruma.html">yanmaz MDF'nin sınıfının nasıl korunduğuna</a> bakın.</li>
        <li><strong>Yüzeyi hazırlayın.</strong> Tozsuz, kuru ve uygun şekilde zımparalanmış bir zemin, katların beklenen kalınlıkta ve tutunmada olmasını sağlar.</li>
      </ol>

      <h2 class="post-h2">Nerelerde kullanılır?</h2>
      <p>Yanma geciktirici sistemler en çok, yangın yönetmeliğinin yüzey malzemelerine koşul getirdiği toplu kullanım alanlarında aranır: oteller, okullar, hastaneler, ofisler, alışveriş merkezleri ve toplantı salonları. İç mekânda mobilya, duvar ve tavan kaplamaları, paneller ve parke; dış mekânda ahşap kapı, pencere ve doğrama için ürünümüz vardır. Hangi yüzeyde hangi sınıfın istendiğini <a href="/blog/ahsap-tavan-duvar-kaplama-yangin-yonetmeligi.html">yönetmelik</a> yazımızda özetledik.</p>

      <h2 class="post-h2">Konuya göre okuyun</h2>
      <ul>
        <li><a href="/blog/b-s1-d0-yangina-tepki-sinifi-nedir.html">B-s1,d0 ne demek? Yangına tepki sınıfı nasıl okunur?</a></li>
        <li><a href="/blog/yangina-tepki-yangin-dayanimi-farki.html">Yangına tepki mi, yangın dayanımı mı? Vernik yangına kaç dakika dayanır?</a></li>
        <li><a href="/blog/sbi-testi-nedir-en-13823.html">SBI testi nedir? Yangına tepki testleri nasıl yapılır?</a></li>
        <li><a href="/blog/yangin-sinifi-boya-degil-sistem.html">Yangın sınıfı boyaya mı ait, sisteme mi? Plaka, astar, son kat ve gramaj</a></li>
        <li><a href="/blog/yanma-geciktirici-vernik-gramaj.html">Yanma geciktirici vernikte gramaj neden belge kadar önemlidir?</a></li>
        <li><a href="/blog/yanmaz-mdf-boyama-sinif-koruma.html">Yanmaz MDF boyanırken yangın sınıfı nasıl korunur?</a></li>
        <li><a href="/blog/ahsap-tavan-duvar-kaplama-yangin-yonetmeligi.html">Yönetmelik ahşap tavan ve duvar kaplamasında hangi yangın sınıfını istiyor?</a></li>
        <li><a href="/blog/yangin-sinifi-belge-kontrol-listesi.html">Otel, okul, hastane işinde yangın sınıfı belgesi nasıl kontrol edilir?</a></li>
      </ul>
      <p class="post-note">Yanma geciktirici kaplamaların performansı; uygulanan sistem, film kalınlığı ve alt zemine göre değişir. Projenizde belirli bir yangın sınıfı talep ediliyorsa, hangi sistemin ve hangi uygulama koşullarının bu sınıfı karşıladığını teknik ekibimizle birlikte netleştirin. Bu yazı genel bilgilendirme amaçlıdır. Yönetmelik, standart ve belge koşulları değişebilir; projenize uygulamadan önce güncel gereklilikler ve ürün belgeleri için mutlaka <a href="/iletisim.html">bizimle</a> ya da yetkili bayimizle iletişime geçin.</p>
""" + sss_blok(p["sss"]) + """
    </div>
  </div>
</section>
""" + ilgili("blog/b-s1-d0-yangina-tepki-sinifi-nedir.html", "blog/yangin-sinifi-boya-degil-sistem.html", "blog/yangin-sinifi-belge-kontrol-listesi.html") + cta("Teknik destek", "Projenizin yangın performansı gereksinimini birlikte değerlendirelim")
POSTS.append(p)

# 2) Spor salonu parkesi
p = dict(yol="blog/spor-salonu-parke-vernik-yenileme.html", etiket="Uygulama Rehberi",
         baslik="Spor Salonu Parkelerinde Vernik Yenileme: Doğru Ürün Nasıl Seçilir?",
         h1="Spor salonu parkelerinde vernik yenileme: doğru ürün nasıl seçilir?",
         lead="Uluslararası organizasyonlara ev sahipliği yapan bir spor kompleksinin parke sahasını su bazlı sistemimizle yeniledik. Bu uygulama üzerinden, spor parkelerinde vernik seçerken nelere dikkat edilmesi gerektiğini anlatıyoruz.",
         ozet="Spor parkesi vernikten ne bekler, geniş yüzeyde renk bütünlüğü nasıl korunur? Su bazlı 700600 verniğimizle tamamlanan bir saha uygulamasından notlar.",
         desc="Spor salonu parkelerinde vernik seçimi: aşınma dayanımı, kayma direnci, parlaklık ve geniş yüzeyde renk bütünlüğü. Su bazlı 700600 vernikle tamamlanan bir saha yenileme uygulaması.",
         tarih_iso="2026-10-06", tarih="6 Ekim 2026", guncel_iso="2026-11-27", guncel="27 Kasım 2026",
         hero="/img/blog/spor-salonu-parke-su-bazli-vernik.jpg", hero_wh=(1400, 584),
         hero_alt="Spor salonu parke sahasında su bazlı vernik uygulaması",
         og="/img/blog/spor-salonu-parke-su-bazli-vernik-og.jpg")
p["govde"] = bas(p) + f"""
<section class="about-section" style="border-top:none; padding-top:12px;">
  <div class="section-inner">
    <figure class="post-hero"><img src="{p['hero']}" alt="{p['hero_alt']}" width="1400" height="584" fetchpriority="high"><figcaption class="post-figcap">Spor salonu parke sahasında vernik yenileme uygulaması.</figcaption></figure>
    <div class="post-body" style="margin-top:40px;">
      <h2 class="post-h2">Spor parkesi vernikten ne bekler?</h2>
      <p>Spor salonu parkesi, konut parkesinden çok daha ağır bir yük altındadır: ani duruş ve dönüşlerde ayakkabı sürtünmesi, top ve ekipman darbeleri, sık temizlik ve neredeyse kesintisiz kullanım. Bu yüzden vernik yalnızca ahşabı korumak için değil, oyunun güvenliği ve sahanın görünümü için de belirleyicidir. Doğru vernik sisteminde şu özellikler aranır:</p>
      <ul>
        <li><strong>Aşınma ve çizilme dayanımı:</strong> yoğun trafiğe ve sürtünmeye karşı uzun ömürlü bir yüzey.</li>
        <li><strong>Dengeli kayma direnci:</strong> oyuncu kaymadan durabilmeli, dönüşlerde de yüzeye takılmamalıdır. Spor zeminleri için EN 14904 gibi standartlar bu dengeyi tanımlar.</li>
        <li><strong>Kontrollü parlaklık:</strong> aşırı parlak bir yüzey salon ışığını yansıtır; oyuncunun görüşünü ve televizyon yayınındaki görüntüyü olumsuz etkiler.</li>
        <li><strong>Düşük koku ve hızlı devreye alma:</strong> kapalı salonlarda su bazlı sistemler, solvent bazlı sistemlere göre genellikle daha düşük koku ve uçucu organik bileşik (VOC) içeriğiyle çalışmayı kolaylaştırır.</li>
        <li><strong>Çizgi ve renk uyumu:</strong> saha çizgileri ve renkli alanlar, vernik katları altında bozulmadan korunmalıdır.</li>
      </ul>

      <h2 class="post-h2">Geniş yüzeyde renk bütünlüğü nasıl korunur?</h2>
      <p>Renkli bir kat uygulandığında en sık karşılaşılan sorun, ek yeri ve tur izleridir. Bir şerit kurumaya başlarken yanına gelen yeni şerit onun üzerine bindiğinde, iki uygulama arasında ton farkı oluşur. Bir basketbol sahası büyüklüğündeki yüzeyde bunu önlemenin yolu, ürünün açık kalma süresini, yani yüzeyin işlenebilir kaldığı süreyi, uygulama hızına göre uzatmaktır.</p>
      <p>Bu uygulamada istenen özel renk tonu, <strong>Esfera Dış Cephe Ahşap Koruyucu (Emprenye) Serisi</strong> ürünlerinden (<strong>7034XX</strong>) hazırlanan özel renk ile oluşturulmuştur. Geniş yüzeyde renk bütünlüğünü korumak, ek yerlerinde ton farkını önlemek ve kurumayı kontrollü şekilde yavaşlatmak için <a href="/arge.html">Ar-Ge</a> birimimizin bu iş için özel olarak hazırladığı katkı malzemesi ile ürünün kuruma süresi uzatılmış ve kat izi oluşumunun önüne geçilerek uygulama kolaylığı sağlanmıştır.</p>

      <h2 class="post-h2">Uygulama adımları</h2>
      <ol>
        <li>Sahadaki vernik sisteminin tamamen yenilenmesi için yüzeyin hazırlanması amacıyla tüm saha sistre edilmiş ve yüzeydeki eski vernik kalıntılarının tamamı uzaklaştırılmıştır.</li>
        <li>Saha için özel renk, Esfera Dış Cephe Ahşap Koruyucu Serisi (7034XX) ile hazırlanmıştır.</li>
        <li>Uygulayıcı firmanın talebi üzerine ürün, geç kuruyacak biçimde modifiye edilmiştir.</li>
        <li>Renk işlemleri tamamlandıktan sonra <strong>Esfera İç Cephe Premium Özel Mat Vernik (700600)</strong> uygulaması yapılmıştır.</li>
        <li>Premium Vernik uygulaması rulo ile yapılmıştır. Ürün, %10 oranında Esfera İC Sertleştirici (190203) ile karıştırılarak hazırlanmış ve %10 su ile inceltilmiştir.</li>
        <li>2 kat Esfera İç Cephe Premium Özel Mat Vernik (700600) uygulaması yapılmıştır.</li>
        <li>3 gün kürlenme süresi beklenmiştir.</li>
      </ol>

      <h2 class="post-h2">Sahadan sonuç</h2>
      <p>Bu çalışmayla, uluslararası spor organizasyonlarına ev sahipliği yapan bir spor kompleksinin sahasının verniği Esfera ürünleri ile yenilenmiştir. Pek çok sahada yapılan bu ve benzeri uygulamalar ile hem Esfera ürünlerinin dayanımı ve performansı hem de Esfera İç Cephe Premium Özel Mat Verniğin (700600) kabiliyetleri ve performansı tekrar tekrar sınanarak onaylanmıştır.</p>
      <p>Spor zemini projelerinde ürün seçimi; sahanın kullanım yoğunluğuna, istenen renk, parlaklık ve uygulama süresine göre planlanmalıdır. Teknik ekibimiz, proje özelindeki taleplere bağlı olarak gerekli renk hazırlığı ve ürün modifikasyonu desteği vererek her proje için gerekli desteği tüm iş ortaklarımıza sunmaktadır.</p>
    </div>
  </div>
</section>
""" + ilgili("blog/su-bazli-boyaya-gecis.html", "blog/boyada-soyulma-yapismama.html", "blog/zimpara-sorunlari.html") + cta("Teknik destek", "Spor zemini projeniz için sistemi birlikte planlayalım")
POSTS.append(p)

# 1) Valresa Renk Trendleri
PDF = "/belgeler/Valresa-Colour-Trends-2026-2027.pdf"
p = dict(yol="blog/valresa-renk-trendleri-2026-2027.html", etiket="Renk Trendleri",
         baslik="2026–2027 Mobilya Renk Trendleri: Valresa Renk Kataloğu",
         h1='<span class="nw">2026–2027</span> Mobilya Renk Trendleri: Valresa Renk Kataloğu',
         lead="Renk makinesi sistemlerimizde en çok tercih edilen renklerden derlenen koleksiyon; mimarlar, iç mimarlar ve mobilya tasarımcıları için seçili RAL tonlarını 17 renk ailesinde sunar.",
         ozet="2026–2027'de öne çıkan mobilya renkleri: renk makinesi sistemlerimizde en çok tercih edilen tonlardan derlenen 17 renk ailesi ve PDF katalog.",
         desc="2026–2027 mobilya renk trendleri: Valresa Renk Kataloğu'ndaki 17 renk ailesi, her birinin karakteri, uygun mobilyalar ve malzeme eşleşmeleri. PDF katalog.",
         tarih_iso="2026-10-05", tarih="5 Ekim 2026", guncel_iso="2026-11-22", guncel="22 Kasım 2026",
         hero="/img/blog/valresa-renk-trendleri-2026-2027.jpg", hero_wh=(1400, 722),
         hero_alt="Valresa 2026–2027 mobilya renk trendleri kataloğu kapağı",
         og="/img/blog/valresa-renk-trendleri-2026-2027-og.jpg")
p["govde"] = bas(p) + f"""
<section class="about-section" style="border-top:none; padding-top:12px;">
  <div class="section-inner">
    <figure class="post-hero"><img src="{p['hero']}" alt="{p['hero_alt']}" width="1400" height="722" fetchpriority="high"></figure>
    <div class="post-body" style="margin-top:40px;">
      <h2 class="post-h2">Koleksiyon hakkında</h2>
      <p>Valresa 2026–2027 Renk Trendleri Koleksiyonu; mimarlar, iç mimarlar ve mobilya tasarımcıları için <strong>seçilmiş RAL renklerini</strong> ve güncel renk trendlerini bir araya getiriyor. Sade ve klasik nötr tonlardan özgün ve etkileyici renklere uzanan geniş renk yelpazesiyle tasarım projelerine ilham veren profesyonel bir renk paleti sunuyor.</p>
      <p>Koleksiyon, <strong>renk makinesi sistemlerimizde en çok tercih edilen renklerden</strong> derlenmiştir. Katalogdaki tonlar, mobilya ve iç mekân uygulamalarında sahada sıkça seçilen renklerdir.</p>
      <p>Renkler, farklı tasarım yaklaşımlarında kolay yorumlanabilmesi ve doğru tonların daha hızlı karşılaştırılabilmesi için tematik renk aileleri altında gruplandırılmıştır. Seçili RAL referanslarıyla hazırlanan koleksiyon, iç mimari, mobilya ve yüzey tasarımında renk kararlarına ilham vermeyi amaçlar.</p>

      <h2 class="post-h2">Katalogda neler var?</h2>
      <ul>
        <li><strong>17 tematik renk ailesi:</strong> Saf Beyazlar (Pure Whites) ve Yumuşak Nötrler (Soft Neutrals) gibi sade ve klasik tonlardan, Kırmızılar (Red Collection) ve Botanik Yeşiller (Botanical Greens) gibi özgün ve etkileyici renklere uzanan geniş bir yelpaze.</li>
        <li><strong>94 seçili RAL tonu:</strong> her ailede, renk kartı ve RAL koduyla.</li>
        <li><strong>Pantone Yılın Renkleri 2017–2026:</strong> son on yılın renk yönelimlerini izlemek için referans.</li>
      </ul>
    </div>
    <div class="pdf-box">
      <div><div class="pdf-box-title">Valresa Colour Trends 2026–2027</div><div class="pdf-box-meta">PDF</div></div>
      <a class="btn-primary" href="{PDF}" target="_blank" rel="noopener"><span>Kataloğu İncele</span>{ARROW}</a>
    </div>
  </div>
</section>

<section class="about-section">
  <div class="section-inner">
    <div class="post-body">
      <h2 class="post-h2">2026–2027'de öne çıkan mobilya renkleri</h2>
      <p>Katalogdaki 17 renk ailesi, renk makinesi sistemlerimizde en çok tercih edilen renklerden derlendi. Aşağıda her ailenin karakterini, hangi mobilyada iyi durduğunu ve hangi malzemelerle eşleştiğini özetledik. Renk şeritleri katalogdaki tonları gösterir; RAL kodları ve büyük renk kartları <a href="{PDF}" target="_blank" rel="noopener">PDF katalogda</a>. Aynı tonları mekânın hissettirmesi gereken duyguya göre görmek için <a href="/blog/mobilyada-renk-secimi-duygu-carki.html">Valresa Duygu Çarkı</a> yazımıza göz atabilirsiniz.</p>
      <div class="renk-aile" id="saf-beyazlar">
        <h3 class="renk-aile-ad">Saf Beyazlar <span>(Pure Whites)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#fcfcfc"></span><span style="background:#fdfdfd"></span><span style="background:#faf9f5"></span><span style="background:#f0efea"></span><span style="background:#f9f5ea"></span><span style="background:#faf3e3"></span><span style="background:#f9efe3"></span></div>
        <p>Saf beyazdan kırık beyaza ve fildişine uzanan, mekânı ferah ve aydınlık gösteren temel aile. Mutfak dolabı, banyo dolabı ve gardıroplarda zamansız bir başlangıç noktasıdır. Soğuk beyazlar mermer ve krom aksesuarla temiz bir görünüm verir; fildişi tonlar açık meşe ve pirinçle daha sıcak durur.</p>
      </div>
      <div class="renk-aile" id="yumusak-notrler">
        <h3 class="renk-aile-ad">Yumuşak Nötrler <span>(Soft Neutrals)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#e8e6e7"></span><span style="background:#dfe0db"></span><span style="background:#c0c0c1"></span><span style="background:#b6b5b3"></span><span style="background:#a5a5a5"></span></div>
        <p>Beyaz kadar keskin olmayan, açık ve hafif gri tonlar; göz yormayan sakin bir zemin oluşturur. Ofis mobilyası, dolap gövdeleri ve geniş duvar panellerinde bütün mekânı toparlar. Açık ahşap, beton görünümlü yüzeyler ve mat siyah metal ayaklarla iyi eşleşir.</p>
      </div>
      <div class="renk-aile" id="sicak-griler">
        <h3 class="renk-aile-ad">Sıcak Griler <span>(Warm Greys)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#bdbdbf"></span><span style="background:#c5c2bb"></span><span style="background:#aaaca7"></span><span style="background:#7d7f76"></span><span style="background:#8c8870"></span></div>
        <p>Kahve ve zeytin alt tonu taşıyan, taşı andıran doğal griler. Salon ünitelerinde, yatak odası mobilyasında ve otel odalarında soğuk durmadan modern bir görünüm verir. Ceviz ve meşe, traverten gibi doğal taşlar, keten kumaş ve bronz aksesuarla uyumludur.</p>
      </div>
      <div class="renk-aile" id="mineral-griler">
        <h3 class="renk-aile-ad">Mineral Griler <span>(Mineral Greys)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#959ea8"></span><span style="background:#7d848c"></span><span style="background:#b7b6b4"></span><span style="background:#989898"></span><span style="background:#787571"></span><span style="background:#53575a"></span><span style="background:#989c9f"></span></div>
        <p>Mavi ve yeşil alt tonlu, serin ve düzenli görünen griler. Ofis mobilyası, mutfak adaları ve banyo dolaplarında çağdaş, teknik bir hava yaratır. Beyaz mermer, beton, paslanmaz çelik ve açık renk ahşapla dengelenir.</p>
      </div>
      <div class="renk-aile" id="grafitler">
        <h3 class="renk-aile-ad">Grafitler <span>(Graphites)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#656764"></span><span style="background:#5d6266"></span><span style="background:#575b5e"></span><span style="background:#4f5054"></span><span style="background:#383d41"></span><span style="background:#323433"></span><span style="background:#454440"></span><span style="background:#47484d"></span><span style="background:#3a4149"></span></div>
        <p>Antrasite yakın koyu griler; siyah kadar sert olmadan derinlik verir. Mutfak dolabı, TV ünitesi, çalışma masası ve metal ayak ya da çerçevelerde güçlü bir çizgi oluşturur. Meşe ve ceviz gibi sıcak ahşaplar, pirinç aksesuar ve açık nötr tonlarla kontrast kurar.</p>
      </div>
      <div class="renk-aile" id="siyahlar">
        <h3 class="renk-aile-ad">Siyahlar <span>(Blacks)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#1a1b1d"></span><span style="background:#070707"></span><span style="background:#0d0e10"></span></div>
        <p>Net ve iddialı bir aile; mobilyanın formunu öne çıkarır. Mutfak adası, raf sistemleri, sandalye ve masa ayakları gibi vurgu parçalarında etkilidir. Açık meşe, beyaz mermer ve pirinç ya da altın tonlu aksesuarla dengeli bir kontrast verir.</p>
      </div>
      <div class="renk-aile" id="kum-ve-krem">
        <h3 class="renk-aile-ad">Kum ve Krem <span>(Sand & Cream)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#e4cba3"></span><span style="background:#f1d5a3"></span><span style="background:#e8bf63"></span><span style="background:#fae470"></span><span style="background:#fed434"></span><span style="background:#f9ad30"></span></div>
        <p>Bej ve kremden güneş sarısına uzanan sıcak, aydınlık tonlar. Açık tonlar mutfak ve yatak odasında yumuşak bir zemin olur; canlı sarılar çocuk odası, kafe ve mağaza mobilyasında enerji katar. Açık ahşap, rattan ve beyazla ferah bir bütün oluşturur.</p>
      </div>
      <div class="renk-aile" id="sarilar-ve-hardallar">
        <h3 class="renk-aile-ad">Sarılar ve Hardallar <span>(Yellows & Mustards)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#f4b103"></span><span style="background:#f5a11a"></span><span style="background:#bd9c4e"></span><span style="background:#9c8b3b"></span></div>
        <p>Altın sarısından okra ve hardala uzanan, retro bir sıcaklık taşıyan tonlar. Sandalye, tek kapak, raf içi ya da döşemeli parça gibi vurgu noktalarında iyi çalışır. Ceviz, koyu yeşil ve lacivert yüzeyler, siyah metal ile karakterli bir eşleşme yapar.</p>
      </div>
      <div class="renk-aile" id="kahveler">
        <h3 class="renk-aile-ad">Sıcak Toprak – Kahveler <span>(Warm Earth – Earth Browns)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#78431a"></span><span style="background:#5e3114"></span><span style="background:#4d271a"></span><span style="background:#391f16"></span><span style="background:#3b2e25"></span><span style="background:#1f1a16"></span><span style="background:#6b513e"></span><span style="background:#443122"></span></div>
        <p>Kil kahvesinden koyu çikolataya uzanan, ahşabın sıcaklığını boyalı yüzeye taşıyan aile. Kütüphane, yatak başlığı, otel ve restoran mobilyasında köklü ve samimi bir hava verir. Krem ve bej tonlar, deri, keten ve pirinçle uyumludur.</p>
      </div>
      <div class="renk-aile" id="terrakota-ve-kil">
        <h3 class="renk-aile-ad">Sıcak Toprak – Terrakota ve Kil <span>(Warm Earth – Terracotta & Clay)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#aa5e22"></span><span style="background:#7e3a27"></span><span style="background:#9d371f"></span><span style="background:#bf511f"></span></div>
        <p>Pişmiş toprağı ve bakırı andıran, Akdeniz esintili turuncu kahveler. Konsol, büfe, duvar paneli ve kafe mobilyasında sıcak bir odak noktası oluşturur. Doğal taş, açık ahşap, rattan ve krem tonlarla doğal bir palet tamamlar.</p>
      </div>
      <div class="renk-aile" id="kirmizilar">
        <h3 class="renk-aile-ad">Kırmızılar <span>(Red Collection)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#740b19"></span><span style="background:#520b13"></span><span style="background:#7e1114"></span><span style="background:#ce1616"></span><span style="background:#2f0f14"></span></div>
        <p>Bordo ve şarap kırmızısı gibi derin tonlardan canlı kırmızıya uzanan aile. Koyu kırmızılar zarif ve sofistike, canlı kırmızı ise enerjik durur; restoran, kafe, mağaza ve vurgu mobilyalarında öne çıkar. Ceviz, siyah metal, pirinç ve kremle iyi eşleşir.</p>
      </div>
      <div class="renk-aile" id="pudra-pembe">
        <h3 class="renk-aile-ad">Pudra Pembe ve Ten Tonları <span>(Dusty Pink & Nude)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#d68f80"></span><span style="background:#e4938f"></span><span style="background:#f2b1b8"></span><span style="background:#b47a90"></span></div>
        <p>Antik pembe, açık pembe ve pastel mora uzanan yumuşak, sıcak tonlar. Yatak odası, çocuk odası, butik mağaza ve kafe mobilyasında samimi bir atmosfer kurar. Açık meşe, beyaz, terrazzo ve altın tonlu aksesuarla uyumludur.</p>
      </div>
      <div class="renk-aile" id="maviler">
        <h3 class="renk-aile-ad">Maviler <span>(Blue Collection)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#365784"></span><span style="background:#10307b"></span><span style="background:#142f54"></span><span style="background:#35668f"></span><span style="background:#09243f"></span><span style="background:#163259"></span><span style="background:#039698"></span></div>
        <p>Laciverdin klasik ağırlığından kobalt ve turkuaza uzanan aile. Lacivertler mutfak dolabı, kütüphane ve ofis mobilyasında güven veren bir derinlik sağlar; turkuaz ise vurgu parçalarında canlılık katar. Pirinç, beyaz mermer ve meşeyle zamansız bir eşleşmedir.</p>
      </div>
      <div class="renk-aile" id="tozlu-maviler">
        <h3 class="renk-aile-ad">Tozlu Maviler <span>(Dusty Blues)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#273643"></span><span style="background:#758497"></span><span style="background:#4d648a"></span><span style="background:#6897b5"></span></div>
        <p>Grimsi, sakin ve dinlendirici mavi tonlar. Banyo dolapları, yatak odası, çocuk odası ve ofis mobilyasında huzurlu bir ortam yaratır. Beyaz, açık ahşap, mat siyah ya da krom aksesuarla sade ve modern durur.</p>
      </div>
      <div class="renk-aile" id="yesiller">
        <h3 class="renk-aile-ad">Yeşiller <span>(Green Collection)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#444839"></span><span style="background:#173a2f"></span><span style="background:#758666"></span><span style="background:#bad1b5"></span><span style="background:#8e9e81"></span><span style="background:#244c43"></span></div>
        <p>Zeytinden çam yeşiline ve açık pastel yeşile uzanan geniş bir aile. Koyu yeşiller mutfak dolabı ve kütüphanede zarif bir derinlik verir; açık tonlar küçük mekânları ferahlatır. Ceviz, meşe, pirinç ve mermerle uyumludur.</p>
      </div>
      <div class="renk-aile" id="botanik-yesiller">
        <h3 class="renk-aile-ad">Botanik Yeşiller <span>(Botanical Greens)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#707460"></span><span style="background:#5d703e"></span><span style="background:#4a7363"></span><span style="background:#233026"></span></div>
        <p>Bitki dünyasından ilham alan, doğal ve dinlendirici yeşiller. Salon, otel, kafe ve mutfak mobilyasında doğayı iç mekâna taşır. Rattan, hasır, açık ahşap, doğal taş ve terrakota tonlarla bütünlük kurar.</p>
      </div>
      <div class="renk-aile" id="grej-ve-taupe">
        <h3 class="renk-aile-ad">Grej ve Taupe <span>(Greige & Taupe Collection)</span></h3>
        <div class="renk-serit" aria-hidden="true"><span style="background:#ae9e89"></span><span style="background:#8c8170"></span><span style="background:#bdb9ad"></span><span style="background:#bcbdb8"></span><span style="background:#c6bdae"></span><span style="background:#a19d97"></span></div>
        <p>Gri ile bej arasında, hem sıcak hem sade duran tonlar; mekânın ana rengi olmaya çok uygundur. Mutfak dolabı, gardırop ve yatak odası mobilyasında sakin ve şık bir temel oluşturur. Meşe, ceviz, keten, pirinç ve mat siyah detaylarla kolayca eşleşir.</p>
      </div>
    </div>
  </div>
</section>

<section class="about-section">
  <div class="section-inner">
    <div class="post-body">
      <h2 class="post-h2">Mobilyada renk seçimi neden önemlidir?</h2>
      <p>Mobilyada renk, bir parçanın mekân içindeki rolünü belirleyen ilk karardır. Aynı form; açık bir nötrde mekâna karışan sakin bir arka plana, koyu bir grafitte ise odak noktasına dönüşür. Renk; ahşap dokusu, metal aksesuar, taş ve kumaş gibi malzemelerle birlikte okunduğu için tek başına değil, projenin bütün malzeme paletiyle birlikte değerlendirilmelidir.</p>
      <p>Aynı ton, yüzeyin parlaklık derecesine ve ışığa göre de farklı algılanır. Mat bir yüzeyde daha yumuşak, parlak bir yüzeyde daha derin ve doygun görünür; gün ışığı ve yapay aydınlatma aynı rengi sıcak ya da soğuk gösterebilir. Bu nedenle renk kararı, nihai yüzey ve ışık koşullarında hazırlanmış bir numune üzerinden onaylanmalıdır.</p>
      <p>Seri üretimde ise rengin her partide aynı çıkması belirleyicidir. RAL gibi standart bir referans kullanmak; tasarımcı, mobilya üreticisi ve boya tedarikçisi arasında aynı rengin aynı kodla konuşulmasını sağlar ve tekrar siparişlerde tutarlılığı korur. İBAVALRESA'nın <a href="/renk-makinesi.html">renk makinesi</a> sistemleri, RAL referanslı renklerin farklı zamanlarda ve farklı üretim partilerinde aynı kaliteyle yeniden hazırlanmasını sağlar; standart kartelalar için <a href="/renk-paleti.html">Renk Paleti</a> sayfasına göz atabilirsiniz.</p>
    </div>
    <p class="post-note">Dijital renkler ekran ayarlarına göre farklı görünebilir; katalogdaki tonlar yalnızca yaklaşık renk referansı olarak değerlendirilmelidir.</p>
  </div>
</section>
""" + ilgili("blog/mobilyada-renk-secimi-duygu-carki.html", "blog/renk-farki-ve-renk-kiyaslama.html", "blog/beyaz-boya-ve-vernikte-sararma.html") + cta("Kartela ve numune", "Projeniz için tonları birlikte seçelim")
POSTS.append(p)

# ── pasif yazılar ──
# Berat (2026-12-30): Renk Trendleri yeni katalog gelene kadar sitede yok. Buradaki
# yazılar üretilmez, listelenmez, sitemap'e girmez; .htaccess adreslerini geçici (302)
# yönlendirir. Geri açmak için: satırı buradan ve .htaccess'teki kuralı silip yeniden çalıştır.
PASIF = {"blog/valresa-renk-trendleri-2026-2027.html", "blog/mobilyada-renk-secimi-duygu-carki.html"}
POSTS = [q for q in POSTS if q["yol"] not in PASIF]
DIS = [q for q in DIS if q["yol"] not in PASIF]
for _y in PASIF:
    if os.path.exists(os.path.join(KOK, _y)):
        os.remove(os.path.join(KOK, _y))
        print("pasif, silindi:", _y)

# ── ilgili yazılar yer tutucularını çöz ──
BILGI = {q["yol"]: (q["etiket"], q["baslik"]) for q in DIS + POSTS}

def _ilgili_coz(m):
    satir = ""
    for yol in m.group(1).split(","):
        etiket, baslik = BILGI[yol]
        satir += (f'\n<a href="/{yol}"><span class="ilgili-etiket">{etiket}</span>'
                  f'<span class="ilgili-ad">{html.escape(baslik)}</span></a>')
    return ('\n<section class="about-section" style="border-top:none; padding-top:0; padding-bottom:0;">\n'
            '  <div class="section-inner">\n    <div class="ilgili">\n'
            '      <h2 class="post-h2">İlgili yazılar</h2>\n      <div class="ilgili-liste">'
            + satir + '\n      </div>\n    </div>\n  </div>\n</section>\n')

for p in POSTS:
    p["govde"] = re.sub(r"<!--ILGILI:([^>]+)-->", _ilgili_coz, p["govde"])

for p in POSTS:
    url = SITE + "/" + p["yol"]
    sayfa(yol=p["yol"], title=p["baslik"] + " — İBAVALRESA Blog", desc=p["desc"], og_img=p["og"], og_type="article",
          schema=[{"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["baslik"], "description": p["desc"],
                   "image": [SITE + p["hero"]], "datePublished": p["tarih_iso"], "dateModified": p.get("guncel_iso", p["tarih_iso"]), "inLanguage": "tr-TR",
                   "author": org, "publisher": org, "mainEntityOfPage": url},
                  {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                      {"@type": "ListItem", "position": 1, "name": "Blog", "item": SITE + "/blog.html"},
                      {"@type": "ListItem", "position": 2, "name": p["baslik"], "item": url}]}]
                 + ([{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                      {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": c}} for q, c in p["sss"]]}] if p.get("sss") else []),
          icerik=p["govde"])

# ── blog ana sayfası (tek sayfa, kategori süzgeci) ──
# Bütün yazılar tek sayfada, kategori kategori bloklanmış olarak durur. Üstteki
# seçici blokları gösterip gizler; JavaScript kapalıysa hepsi görünür kalır.
TUM = sorted(DIS + POSTS, key=lambda q: q["tarih_iso"], reverse=True)  # yeniden eskiye
KAT_SIRA = ["Uygulama Rehberi", "Yüzey Sorunları", "Dış Mekân Ahşap", "İç Mekân Ahşap", "Su Bazlı Rehber",
            "Ürün Teknolojisi", "Yangın Güvenliği", "Renk Trendleri"]

bilinmeyen = {q["etiket"] for q in TUM} - set(KAT_SIRA)
assert not bilinmeyen, "KAT_SIRA'ya eklenmemiş kategori: %s" % bilinmeyen

gruplar = [(k, [q for q in TUM if q["etiket"] == k]) for k in KAT_SIRA]
gruplar = [(k, v) for k, v in gruplar if v]


def kimlik(kat):
    tr = str.maketrans("çğıöşüâîûÇĞİÖŞÜÂÎÛ", "cgiosuaiucgiosuaiu")
    return re.sub(r"[^a-z0-9]+", "-", kat.translate(tr).lower()).strip("-")


def kart(q, ilk):
    w, h = q["hero_wh"]
    yuk = 'fetchpriority="high"' if ilk else 'loading="lazy"'
    return f"""
        <a class="post-card" href="/{q['yol']}">
          <img src="{q['hero']}" alt="{q['hero_alt']}" width="{w}" height="{h}" {yuk}>
          <div class="post-card-body">
            <div class="post-card-tag">{q['etiket']}</div>
            <div class="post-card-title">{q['h1'] if 'nw' in q.get('h1', '') else q['baslik']}</div>
            <p class="post-card-desc">{q['ozet']}</p>
            <div class="post-card-foot"><span>{q['tarih']}</span><span>Yazıyı oku →</span></div>
          </div>
        </a>"""


# ── günün okuma önerisi ──
# Bütün yazılar tek bir sırada dizilir ve her gün bir sonrakine geçilir; sıra
# bitince başa döner. Yeni yazı eklendiğinde sıraya kendiliğinden katılır ve
# döngü uzar. Sıra kategoriler arasında dönüşümlü kurulur, böylece arka arkaya
# iki gün aynı konu gelmez (küçük kategoriler tükenince sonlarda tekrar olur).
def gunluk_sira(gruplar):
    kalan = {k: list(v) for k, v in gruplar}
    toplam = sum(len(v) for v in kalan.values())
    sira, onceki = [], None
    while len(sira) < toplam:
        aday = [k for k, v in kalan.items() if v and k != onceki] or [k for k, v in kalan.items() if v]
        k = max(aday, key=lambda x: len(kalan[x]))    # en kalabalık kategoriden al
        sira.append(kalan[k].pop(0))
        onceki = k
    return sira

GUN_SIRA = gunluk_sira(gruplar)

gunun_veri = json.dumps([{"yol": "/" + q["yol"], "etiket": q["etiket"],
                          "baslik": q["baslik"], "ozet": q["ozet"],
                          "hero": q["hero"], "alt": q["hero_alt"]} for q in GUN_SIRA],
                        ensure_ascii=False)

_ilk = GUN_SIRA[0]
gunun = f"""
    <a class="gunun" id="gunun" href="/{_ilk['yol']}">
      <img src="{_ilk['hero']}" alt="{html.escape(_ilk['hero_alt'])}" width="1400" height="722" loading="lazy">
      <div class="gunun-metin">
        <div class="gunun-ust">Günün okuma önerisi <span>{_ilk['etiket']}</span></div>
        <div class="gunun-ad">{html.escape(_ilk['baslik'])}</div>
        <p class="gunun-ozet">{html.escape(_ilk['ozet'])}</p>
      </div>
    </a>"""

secici = '\n    <div class="kat-sec" id="kat-sec">'
secici += f'\n      <a href="#tumu" data-kat="tumu" aria-current="true">Tümü <i>{len(TUM)}</i></a>'
for kat, yazilar in gruplar:
    secici += f'\n      <a href="#{kimlik(kat)}" data-kat="{kimlik(kat)}">{kat} <i>{len(yazilar)}</i></a>'
secici += "\n    </div>"

bloklar, ilk_kart = "", True
for kat, yazilar in gruplar:
    bloklar += (f'\n    <div class="kat-blok" data-kat="{kimlik(kat)}">'
                f'\n      <div class="kat-baslik"><h2>{kat}</h2>'
                f'<span class="kat-sayi">{len(yazilar)} yazı</span></div>'
                f'\n      <div class="post-list">')
    for q in yazilar:
        bloklar += kart(q, ilk_kart)
        ilk_kart = False
    bloklar += "\n      </div>\n    </div>"

# Süzgeç: adres çubuğundaki # ile çalışır, paylaşılan bağlantı da aynı kategoriyi açar
SUZGEC = """
<script>
(function () {
  // Günün okuma önerisi: her gün sıradaki yazı, sıra bitince başa döner
  var gunler = __GUNLER__;
  var kutu = document.getElementById('gunun');
  if (kutu && gunler.length) {
    var d = new Date();
    var gun = Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000);
    var y = gunler[((gun % gunler.length) + gunler.length) % gunler.length];
    kutu.href = y.yol;
    kutu.querySelector('img').src = y.hero;
    kutu.querySelector('img').alt = y.alt;
    kutu.querySelector('.gunun-ust span').textContent = y.etiket;
    kutu.querySelector('.gunun-ad').textContent = y.baslik;
    kutu.querySelector('.gunun-ozet').textContent = y.ozet;
  }
})();
(function () {
  var sec = document.getElementById('kat-sec');
  if (!sec) return;
  var dugmeler = sec.querySelectorAll('a[data-kat]');
  var bloklar = document.querySelectorAll('.kat-blok');
  function uygula(kat) {
    var bulundu = false;
    dugmeler.forEach(function (d) {
      var secili = d.dataset.kat === kat;
      if (secili) bulundu = true;
      d.setAttribute('aria-current', secili ? 'true' : 'false');
    });
    if (!bulundu) return uygula('tumu');
    bloklar.forEach(function (b) {
      b.hidden = kat !== 'tumu' && b.dataset.kat !== kat;
    });
  }
  dugmeler.forEach(function (d) {
    d.addEventListener('click', function (e) {
      e.preventDefault();
      uygula(d.dataset.kat);
      history.replaceState(null, '', d.dataset.kat === 'tumu' ? location.pathname : '#' + d.dataset.kat);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  });
  uygula((location.hash || '#tumu').slice(1));
})();
</script>
"""

liste = f"""
<section class="about-section" style="padding-top: 148px; padding-bottom: 24px; border-top: none;">
  <div class="section-inner">
    <div class="section-tag">Blog</div>
    <h1 class="blog-h1">Renk, yüzey ve boya üzerine</h1>
    <p class="about-lead" style="max-width:680px;font-size:clamp(14px,1.3vw,18px);color:var(--text2);">Uygulama rehberleri, yüzey sorunlarına çözümler ve ahşap, mobilya ve sanayi boyaları üzerine İBAVALRESA'dan notlar.</p>{secici}{gunun}
  </div>
</section>

<section class="about-section" style="border-top:none; padding-top:8px; padding-bottom:72px;">
  <div class="section-inner">{bloklar}
  </div>
</section>
{SUZGEC.replace("__GUNLER__", gunun_veri)}"""

sayfa(yol="blog.html", title="Blog — İBAVALRESA",
      desc="Uygulama rehberleri, yüzey sorunlarına çözümler ve ahşap, mobilya ve sanayi boyaları üzerine İBAVALRESA blog yazıları.",
      og_img=TUM[0]["og"], og_type="website",
      schema=[{"@context": "https://schema.org", "@type": "Blog", "name": "İBAVALRESA Blog", "url": SITE + "/blog.html", "inLanguage": "tr-TR",
               "publisher": org,
               "blogPost": [{"@type": "BlogPosting", "headline": q["baslik"], "url": SITE + "/" + q["yol"], "datePublished": q["tarih_iso"]} for q in TUM]}],
      icerik=liste)

# ── sitemap: blog bölümü her üretimde yeniden yazılır (blog 2026-12-30'da yayına açıldı) ──
def son_degisim(q):
    m = re.search(r'"dateModified": "([0-9-]+)"', open(os.path.join(KOK, q["yol"]), encoding="utf-8").read())
    return m.group(1) if m else q["tarih_iso"]

_sm = os.path.join(KOK, "sitemap.xml")
_x = open(_sm, encoding="utf-8").read()
_x = re.sub(r"  <!-- BLOG -->.*?<!-- /BLOG -->\n", "", _x, flags=re.S)
_satir = [("blog.html", max(son_degisim(q) for q in TUM), "0.7")] + [(q["yol"], son_degisim(q), "0.6") for q in TUM]
_blok = "  <!-- BLOG -->\n" + "".join(
    f"  <url>\n    <loc>{SITE}/{y}</loc>\n    <lastmod>{t}</lastmod>\n    <priority>{o}</priority>\n  </url>\n"
    for y, t, o in _satir) + "  <!-- /BLOG -->\n"
open(_sm, "w", encoding="utf-8").write(_x.replace("</urlset>", _blok + "</urlset>"))
print("sitemap:", len(_satir), "blog adresi")
