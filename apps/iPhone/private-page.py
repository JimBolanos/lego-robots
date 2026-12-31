# Builds a copy that needs no other site: python3 private-page.py OUTPUT_FOLDER
# Pictures (smaller) and programs go inside. PDFs and videos are links to GitHub.
import base64, io, json, os, pathlib, re, sys
from multiprocessing import Pool
from PIL import Image

here = pathlib.Path(__file__).parent
repo = here.parent.parent
out = pathlib.Path(sys.argv[1])
IMG = re.compile(r'\.(png|jpe?g|gif|webp)$', re.I)
TXT = re.compile(r'\.(nqc|nxc|py|lsc|txt)$', re.I)


def shrink(path):
    im = Image.open(repo / path)
    im = im.convert('RGBA' if 'A' in im.getbands() or 'transparency' in im.info else 'RGB')
    im.thumbnail((520, 520))
    data = io.BytesIO()
    im.save(data, 'WEBP', quality=58)
    return path, base64.b64encode(data.getvalue()).decode()


def covers(paths):
    # The pictures that the page may use as the cover of a folder.
    found, folders = set(), {}
    for p in paths:
        parts = p.split('/')
        for i in range(1, min(len(parts), 4)):
            folders.setdefault('/'.join(parts[:i]), []).append(p)
    for d, imgs in folders.items():
        stem = lambda p: os.path.basename(p).rsplit('.', 1)[0]
        same = [p for p in imgs if stem(p) == os.path.basename(d)]
        named = [p for p in imgs if re.search('portada|cover', stem(p), re.I)]
        found.add((same or named or sorted(imgs, key=lambda p: (p.count('/'), p)))[0])
    return found | {p for p in paths if p.startswith('assets/') or '/imagenes/' in p}


def page():
    s = (here / 'app/index.html').read_text()

    def swap(old, new):
        nonlocal s
        assert s.count(old) == 1, (s.count(old), old)
        s = s.replace(old, new)

    def cut(a, b, new=''):
        nonlocal s
        i = s.index(a)
        s = s[:i] + new + s[s.index(b, i):]

    s = re.sub(r'<link rel="(manifest|icon|apple-touch-icon)".*?>\n', '', s)
    s = re.sub(r'<meta name="(apple-mobile.*?|mobile-web.*?|robots)".*?>\n', '', s)
    swap('<title>MINDSTORMS Encyclopedia</title>', '<title>MINDSTORMS Encyclopedia</title>\n<meta name="claude:search" content="Fan encyclopedia of LEGO MINDSTORMS and other programmable LEGO robots. Pick a brick, a set and a robot, see its pictures, read and copy its programs, and open its building instructions and videos. Dark page with colourful cards, in Spanish and English.">')
    s = re.sub(r'(?<![\w.])history\.', 'nav.', s)
    s = re.sub(r'(?<![\w.])localStorage\.', 'store.', s)
    swap('<script>\n', '''<script>
let store; try{store=localStorage;store.getItem('x')}catch{const m={};store={getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=v}}
const nav={state:null,list:[null],
  replaceState(s){this.list[this.list.length-1]=this.state=s},
  pushState(s){this.list.push(s);this.state=s},
  back(){if(this.list.length<2)return;this.list.pop();this.state=this.list.at(-1);dispatchEvent(new PopStateEvent('popstate',{state:this.state}))}};
// Pictures are kept in packs, one per group of robots. TEXT holds the programs.
const packs={}, getJson=async f=>{const r=await fetch(f); if(!r.ok) throw new Error(r.status); return r.json()};
let TEXT={}, PACK=new Map();
async function picture(p){
  const n=PACK.get(p); if(n===undefined) return null;
  packs[n]??=getJson(`pics-${n}.json`).then(Object.fromEntries).catch(e=>{delete packs[n]; throw e});
  const d=(await packs[n])[p]; return d&&'data:image/webp;base64,'+d;
}
const seen=new IntersectionObserver(list=>{for(const e of list) if(e.isIntersecting){seen.unobserve(e.target); picture(e.target.dataset.p).then(s=>{if(s) e.target.src=s}).catch(()=>{})}},{rootMargin:'300px'});
const pic=(p,alt,cls='')=>{const i=el('img',{alt,className:cls}); i.dataset.p=p; seen.observe(i); return i};
''')
    swap("el('img',{loading:'lazy',src:url(good),alt:name})", 'pic(good,name)')
    swap("const pic=k==='img'?f:(k==='videos'?poster:null);", "const face=k==='img'?f:(k==='videos'?poster:null);")
    swap("c.append(pic?el('div',{className:'thumb'},el('img',{loading:'lazy',src:url(pic.p),alt:base(f.p)}))", "c.append(face?el('div',{className:'thumb'},pic(face.p,base(f.p)))")
    # Box art of other sites cannot load here.
    swap("const sources=dir==='Lego NXT 1.0'", "const sources=dir!=='Lego NXT 1.0'?[]:true")
    swap('[...(local?ALPHA.slice(0,1):ALPHA)]', 'ALPHA.slice(0,1)')
    cut('async function loadCard(name){', 'function go(step){', '''async function loadCard(name){
  const p='assets/'+name;
  return TEXT[p]?URL.createObjectURL(new Blob([TEXT[p]],{type:'image/svg+xml'})):picture(p).catch(()=>null);
}
''')
    cut('  const p=\'Lego Robot Inventor/README.md\';\n  try{\n', '    PICS=', "  const p='Lego Robot Inventor/README.md';\n  try{\n    const txt=TEXT[p];\n")
    # Opening a file
    cut('  if(k===\'videos\'){\n    const v=', 'const link=(text,href)=>', '''  const raw=RAW+enc(f.p);
  if(k==='img'){ body.append(pic(f.p,base(f.p),'big')); ctrl.append(link(w().full,raw)); return; }
  if(TEXT[f.p]!==undefined) return showProgram(f,TEXT[f.p]);
  const poster=files.find(x=>isImg(x.p)&&x.p.replace(/\\.\\w+$/,'')===f.p.replace(/\\.\\w+$/,''));
  body.append(el('div',{className:'out'},...(poster?[pic(poster.p,'')]:[]),
    link({videos:'▶ '+w().video,docs:'📘 '+w().doc}[k]||t().download,raw),el('p',{className:'how',textContent:mb(f.s)+' · '+w().outside}),github()));
}
''')
    swap("let blob=null", "let blob=null") if 'let blob=null' in s else None
    cut(' if(pdf){pdf.destroy()', "\nconst button=", ' }')
    cut("  if(pdf&&/^Arrow", "\n});\n// Read the home", '')
    cut("  const v=document.querySelector('video')", '});\n// Read the home', '') if "const v=document.querySelector('video')" in s else None
    cut('async function download(f,b){', 'const ok=async')
    cut('// iOS opens its Share menu', 'const ok=async')
    swap("link('code.pybricks.com ↗','https://code.pybricks.com')", "link('code.pybricks.com ↗','https://code.pybricks.com')")
    swap("share:'Guardar o compartir'", "full:'Tamaño completo ↗',video:'Ver el video ↗',doc:'Abrir el PDF ↗',outside:'Se abre desde GitHub, fuera de esta página.',share:''")
    swap("share:'Save or share'", "full:'Full size ↗',video:'Watch the video ↗',doc:'Open the PDF ↗',outside:'Opens from GitHub, outside this page.',share:''")
    swap("IOS&&!navigator.standalone&&", 'false&&')
    swap("$('local').hidden=$('studio').hidden=IOS", "$('local').hidden=$('studio').hidden=true")
    swap("type==='dir'&&window.showDirectoryPicker&&!local", 'false')
    cut('async function loadHome(){', 'async function start(){', "async function loadHome(){ try{setHome(await getJson('home.json'))}catch{} }\n")
    cut('  const home=loadHome();\n', '  await home;', '''  const home=loadHome();
  try{
    const [list,text]=await Promise.all([getJson('catalog.json'),getJson('programs.json')]);
    files=list.map(([p,s])=>({p,s})); PACK=new Map(list.filter(x=>x.length>2).map(x=>[x[0],x[2]])); TEXT=Object.fromEntries(text);
    say(t().ready(files.length));
  }catch{ say(t().fail) }
''')
    swap("navigator.serviceWorker?.register('sw.js').catch(()=>{});\n", '')
    swap('/* phone */', '/* phone */\n.out{display:flex;flex-direction:column;gap:14px;align-items:center;text-align:center}.out img{max-width:100%;max-height:45vh;border-radius:12px;background:#fff}')
    return s


def write(name, rows):
    text = '[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in rows) + '\n]\n'
    (out / name).write_text(text)


if __name__ == '__main__':
    out.mkdir(parents=True, exist_ok=True)
    sizes = {p: s for p, s in json.loads((here / 'app/catalog.json').read_text()) if not p.startswith('apps/') and (repo / p).exists()}
    imgs = sorted(p for p in sizes if IMG.search(p))
    front = covers(imgs)
    pack, packs, last, size = {}, [], None, 0
    with Pool(4) as pool:
        small = dict(pool.imap(shrink, imgs, 16))
    for p in sorted(imgs, key=lambda p: (p not in front, p)):
        group = (p in front, p.split('/')[0])
        if group != last or size > 2_500_000:
            packs.append([])
            last, size = group, 0
        packs[-1].append([p, small[p]])
        size += len(small[p])
        pack[p] = len(packs) - 1
    for i, rows in enumerate(packs):
        write(f'pics-{i}.json', rows)
    write('catalog.json', [[p, s] + ([pack[p]] if p in pack else []) for p, s in sizes.items()])
    keep = [p for p in sizes if TXT.search(p) or p == 'Lego Robot Inventor/README.md' or p.startswith('assets/') and p.endswith('.svg')]
    write('programs.json', [[p, (repo / p).read_bytes().decode('utf-8', 'replace')] for p in keep])
    (out / 'home.json').write_text((repo / 'assets/home.json').read_text())
    (out / 'nxt10.webp').write_bytes((here / 'app/nxt10.webp').read_bytes())
    (out / 'index.html').write_text(page())
