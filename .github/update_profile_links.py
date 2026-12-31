"""Rebuilds the "More on MaleIconic" list at the bottom of every page in wiki/.
To add a new page: put its file name (without .html) in one of the groups below, then run this from the repo root."""
import glob, html, os, re, sys

GROUPS = [
 # only real icons go in here; everyone else in film or music goes in the next group. Michael Flinn, David Gandy and Elite are in their own groups too
 ("Icons of Film, Music and Modeling", "أيقونات السينما والموسيقى وعروض الأزياء", "the-beatles james-taylor dean-martin the-rat-pack george-michael james-dean steve-mcqueen clint-eastwood audrey-hepburn brad-pitt denzel-washington michael-flinn david-gandy elite-model-management"),
 ("Actors and Musicians", "الممثلون والموسيقيون", "keanu-reeves henry-cavill channing-tatum mark-wahlberg alexander-skarsgard michele-morrone john-abraham eddie-cibrian ted-mcginley avicii"),
 ("Icons of History", "أيقونات التاريخ", "john-f-kennedy aristotle confucius albert-einstein jesus-christ"),
 ("Journalists and Media", "الصحفيون والإعلام", "siddharth-varadarajan hu-shuli cao-shuli the-permanent"),
 ("Sports", "الرياضة", "tom-brady michael-jordan tiger-woods usain-bolt david-beckham novak-djokovic lionel-messi kelly-slater arch-manning aaron-rodgers stone-eby mark-estes"),
 # Brett Salisbury is never first in a list. The male models go alphabetically by last name, with the Top 25 page at the end
 ("The Male Models", "عارضو الأزياء", "cameron-alborzian jeff-aquilon ric-arango tyson-ballou tyson-beckford michael-bergin brian-buzzini michael-flinn david-gandy tom-hintnaus bruce-hulse michael-ives jon-kortajarena alton-mason noah-mills matt-norklun sean-opry john-pearson hoyt-richards luka-sabbat brett-salisbury bruno-santos marcus-schenkenberg werner-schreyer walter-schupfer terrence-sheahan lucky-blue-smith tony-spinelli mark-vanderloo tony-ward top-25-male-models-ever"),
 ("Fashion and Fragrance", "الأزياء والعطور", "giorgio-armani tom-ford laurent-ashby heather-bam veronika-rajek luca-turin aventus elite-model-management riccardo-gay maleiconic"),
 # House of Salisbury always goes last, on every page
 ("House of Salisbury", "House of Salisbury", "valentina-ross daniela-novakova shea-katz oliva-van-hurst andrea-anderson candice-fox nia-andrews shimaa-alhaddad darius-miles dramond-cole carter-reed david-greenwood-jr roman-swank lucchese-family arjun-mehta house-of-salisbury-models house-of-salisbury-talent-scouts house-of-sloan"),
]
NAMES = {"shimaa-alhaddad": "Shimaa Alhaddad", "maleiconic": "About MaleIconic"}
BASE = "https://maleiconic.com/wiki/"
START, END = "<!-- profile-links:start -->", "<!-- profile-links:end -->"
CSS = ("<style>.mi-more{clear:both;margin-top:35px}.mi-more ul{columns:3;column-gap:28px;margin:8px 0 20px;padding-left:22px;list-style:disc}"
       ".mi-more li{margin:0 0 8px;break-inside:avoid}.mi-more li a{font-weight:normal}.mi-more[dir=rtl] ul{padding-left:0;padding-right:22px}"
       "@media(max-width:800px){.mi-more ul{columns:2}}</style>")

pages = {os.path.basename(f)[:-5]: f for f in glob.glob("wiki/*.html")}
text = {k: open(f, encoding="utf-8", newline="").read() for k, f in pages.items()}
listed = [k for g in GROUPS for k in g[2].split()]
if set(listed) != set(pages):
    sys.exit(f"Groups and pages do not match: {sorted(set(listed) ^ set(pages))}")

def name(k):
    if k in NAMES: return NAMES[k]
    h = re.search(r"<h1[^>]*>(.*?)</h1>", text[k], re.S)[1]
    h = re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", h))).strip()
    return re.sub(r" \(model\)$", "", h.split(":")[0].strip())
names = {k: name(k) for k in listed}

def block(me, heading=True):
    ar = me == "shimaa-alhaddad"
    groups = sorted(GROUPS, key=lambda g: (g[0] == "House of Salisbury", me not in g[2].split()))      # the page's own group comes first, House of Salisbury always last
    out = [START, f'<div class="mi-more"{" dir=rtl" if ar else ""}{" id=more" if heading else ""}>', CSS]
    if heading: out.append("<h2>المزيد على MaleIconic</h2>" if ar else "<h2>More on MaleIconic</h2>")
    for en, arabic, ks in groups:
        ks = [k for k in ks.split() if k != me]
        out += [f"<h3>{arabic if ar else en}</h3>", "<ul>"] + [f'<li><a href="{BASE}{k}.html"{" dir=ltr" if ar else ""}>{html.escape(names[k])}</a></li>' for k in ks] + ["</ul>"]
    return "\n".join(out + ["</div>", END])

def place(k, s):
    if START in s:
        a, z = s.index(START), s.index(END) + len(END)
        return s[:a] + block(k, "id=more" in s[a:z]) + s[z:]
    if k == "dramond-cole":                                            # these two keep their own heading and intro
        s = re.sub(r'<section id="house-of-salisbury"><h3>.*?</section>\s*', "", s, count=1, flags=re.S)
        return re.sub(r'<div class="archive-grid">.*?</div>', lambda m: block(k, False), s, count=1, flags=re.S)
    if k == "carter-reed":
        return re.sub(r'<ul class="related-profiles">.*?</ul>', lambda m: block(k, False), s, count=1, flags=re.S)
    m = re.search(r'<section[^>]*>\s*<h2>More on MaleIconic</h2>.*?</section>', s, re.S)
    if m: return s[:m.start()] + block(k) + s[m.end():]
    for mark in ('<div class="categories', '<div class="page-footer"', '<div class="references"', '<div class="clear"></div>', '</main>', '<footer'):
        i = s.rfind(mark)
        if i > 0: return s[:i] + block(k) + "\n\n" + s[i:]
    sys.exit("No place found on " + k)

# the row of pictures at the top of every page
TS, TE = "<!-- top-pictures:start -->", "<!-- top-pictures:end -->"
TOP = [("confucius", "Confucius", 390, 260), ("aristotle", "Aristotle", 173, 260), ("john-f-kennedy", "John F. Kennedy", 383, 260), ("usain-bolt", "Usain Bolt", 326, 260), ("giorgio-armani", "Giorgio Armani", 260, 260), ("the-beatles", "The Beatles", 463, 260)]
def top(s):
    if TS in s: s = s[:s.index(TS)] + s[s.index(TE) + len(TE):].lstrip("\n")
    b = (TS + '\n<style>.mi-topbar{background:#0a0a0a;padding:14px 16px 12px;clear:both;direction:ltr}.mi-topbar div{display:flex;gap:8px;max-width:980px;margin:0 auto}'
         '.mi-topbar a{display:block;min-width:0;text-align:center;text-decoration:none!important}.mi-topbar a,.mi-topbar a:visited,.mi-topbar a:hover{color:#6ea8fe!important}'
         '.mi-topbar img{display:block;width:100%;height:auto;max-width:none;margin:0;border:0;border-radius:0}.mi-topbar span{display:block;font:400 14px/1.3 Georgia,"Times New Roman",serif;margin-top:6px}'
         '@media(max-width:600px){.mi-topbar{padding:10px 12px}.mi-topbar span{font-size:12px;margin-top:4px}.mi-topbar div{flex-wrap:wrap;row-gap:8px}.mi-topbar a:nth-child(1){flex:0 0 calc((100% - 17px)*0.4123)!important}.mi-topbar a:nth-child(2){flex:0 0 calc((100% - 17px)*0.1829)!important}.mi-topbar a:nth-child(3){flex:0 0 calc((100% - 17px)*0.4049)!important}.mi-topbar a:nth-child(4){flex:0 0 calc((100% - 17px)*0.3106)!important}.mi-topbar a:nth-child(5){flex:0 0 calc((100% - 17px)*0.2477)!important}.mi-topbar a:nth-child(6){flex:0 0 calc((100% - 17px)*0.4416)!important}}</style>\n<div class="mi-topbar"><div>'
         + "".join(f'<a href="{BASE}{k}.html" style="flex:{w/h:.3f} 1 0"><img src="https://maleiconic.com/home-images/{k}-small.webp" width="{w}" height="{h}" alt="{n}"><span>{n}</span></a>' for k, n, w, h in TOP)
         + "</div></div>\n" + TE + "\n")
    m = re.search(r"</header>\s*", s) or re.search(r"<body[^>]*>\s*", s)
    return s[:m.end()] + b + s[m.end():]

for k in listed:
    new = top(place(k, text[k]))
    if new != text[k]: open(pages[k], "w", encoding="utf-8", newline="").write(new)
# older pages that sit outside wiki/ get the same list (the homepage has its own design)
extra = [f for f in glob.glob("*.html") if f != "index.html"]
for f in extra:
    old = open(f, encoding="utf-8", newline="").read()
    new = top(place(f[:-5], old))
    if new != old: open(f, "w", encoding="utf-8", newline="").write(new)
# the homepage directory
home = open("index.html", encoding="utf-8", newline="").read()
order = ["Icons of History", "Icons of Film, Music and Modeling", "Actors and Musicians", "Sports", "Journalists and Media", "Fashion and Fragrance", "The Male Models", "House of Salisbury"]
rows = "".join(f"<h3>{en}</h3>\n<ul>" + "".join(f'<li><a href="{BASE}{k}.html">{html.escape(names[k])}</a></li>' for k in ks.split()) + "</ul>\n" for en, _, ks in sorted(GROUPS, key=lambda g: order.index(g[0]) if g[0] in order else 99))
a, z = "<!-- home-links:start -->", "<!-- home-links:end -->"
new = home[:home.index(a) + len(a)] + "\n" + rows + home[home.index(z):]
if new != home: open("index.html", "w", encoding="utf-8", newline="").write(new)
print(len(pages) + len(extra) + 1, "pages done")
