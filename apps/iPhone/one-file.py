# Puts the web app in one HTML file: python3 one-file.py OUTPUT.html
import base64, pathlib, re, sys
app = pathlib.Path(__file__).parent / 'app'
b64 = lambda name: base64.b64encode((app / name).read_bytes()).decode()
s = (app / 'index.html').read_text()

def swap(old, new):
    global s
    assert old in s, old
    s = s.replace(old, new)

s = re.sub(r'<link rel="(manifest|icon)".*?>\n', '', s)
swap('href="icon-180.png"', f'href="data:image/png;base64,{b64("icon-180.png")}"')
swap("'nxt10.webp'", f"'data:image/webp;base64,{b64('nxt10.webp')}'")
swap("navigator.serviceWorker?.register('sw.js').catch(()=>{});\n", '')
swap("await (await ok(fetch('catalog.json'))).json()", "JSON.parse(await part64('catalog').text())")
swap("import('./pdf.min.mjs')", "import(URL.createObjectURL(part64('pdf')))")
swap("'pdf.worker.min.mjs'", "URL.createObjectURL(part64('worker'))")
swap('if(IOS&&!navigator.standalone', 'if(false')  # no Home Screen hint
# A file has no safe place for history and storage in every viewer, so they are kept in memory if needed.
s = re.sub(r'(?<![\w.])history\.', 'nav.', s)
s = re.sub(r'(?<![\w.])localStorage\.', 'store.', s)
swap('<script>\n', '''<script>
const part64=id=>new Blob([Uint8Array.from(atob(document.getElementById('file-'+id).textContent),c=>c.charCodeAt(0))],{type:'text/javascript'});
let store; try{store=localStorage;store.getItem('x')}catch{const m={};store={getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=v}}
const nav={state:null,list:[null],
  replaceState(s){this.list[this.list.length-1]=this.state=s},
  pushState(s){this.list.push(s);this.state=s},
  back(){if(this.list.length<2)return;this.list.pop();this.state=this.list.at(-1);dispatchEvent(new PopStateEvent('popstate',{state:this.state}))}};
''')
parts = ''.join(f'<script type="text/plain" id="file-{i}">{b64(n)}</script>\n' for i, n in
                [('pdf', 'pdf.min.mjs'), ('worker', 'pdf.worker.min.mjs'), ('catalog', 'catalog.json')])
swap('<script>\nconst part64', parts + '<script>\nconst part64')
pathlib.Path(sys.argv[1]).write_text(s)
