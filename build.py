import re, html, json
md=open('content.md').read()
pages=re.split(r'\n## Trang \d+\n','\n'+md)[1:]
assert len(pages)==14, len(pages)
def inline(s):
    s=html.escape(s.strip())
    return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
def convert(p):
    lines=p.strip().split('\n'); out=[]; i=0
    while i<len(lines):
        l=lines[i].strip()
        if not l: i+=1; continue
        if l.startswith('# '): out.append(f'<h1>{inline(l[2:])}</h1>'); i+=1; continue
        if l.startswith('### '): out.append(f'<h3>{inline(l[4:])}</h3>'); i+=1; continue
        if l.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                cells=[c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(set(c)<=set('- ') for c in cells): rows.append(cells)
                i+=1
            t='<table><tr>'+''.join(f'<th>{inline(c)}</th>' for c in rows[0])+'</tr>'
            for r in rows[1:]: t+='<tr>'+''.join(f'<td>{inline(c)}</td>' for c in r)+'</tr>'
            out.append(t+'</table>'); continue
        if l.startswith('>'):
            q=[]
            while i<len(lines) and lines[i].strip().startswith('>'):
                q.append(lines[i].strip()[1:].strip()); i+=1
            out.append('<div class="box">'+'<br>'.join(inline(x) for x in q if x)+'</div>'); continue
        if re.match(r'^(-|\+|\d+\.) ',l):
            items=[]
            while i<len(lines) and (re.match(r'^(-|\+|\d+\.) ',lines[i].strip()) or (lines[i].startswith('   ') and lines[i].strip())):
                s=lines[i].strip()
                if re.match(r'^(-|\+|\d+\.) ',s): items.append(re.sub(r'^(-|\+|\d+\.) ','',s))
                else: items[-1]+=' '+s
                i+=1
            out.append('<ul>'+''.join(f'<li>{inline(x)}</li>' for x in items)+'</ul>'); continue
        out.append(f'<p>{inline(l)}</p>'); i+=1
    return '\n'.join(out)
html_pages=[convert(p) for p in pages]

template='''<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0B2D6B">
<title>Sổ tay Văn hóa ứng xử — Trường Đại học Kinh tế, Đại học Huế</title>
<meta name="description" content="Sổ tay Văn hóa ứng xử dành cho người học — Trường Đại học Kinh tế, Đại học Huế.">
<style>
*{box-sizing:border-box}html,body{height:100%}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;background:radial-gradient(120% 120% at 50% 0%,#1d3f8f 0%,#0B2D6B 55%,#071d47 100%);color:#fff;overflow:hidden}
#stage{height:calc(100dvh - 92px);display:flex;align-items:center;justify-content:center;padding:8px}
#page{background:#fffdf4;color:#1c2b4a;width:min(680px,100%);height:100%;border-radius:12px;overflow-y:auto;padding:22px 22px 30px;font-size:18.5px;line-height:1.55;box-shadow:0 18px 34px rgba(0,0,0,.5);-webkit-overflow-scrolling:touch}
#page h1{font-size:27px;line-height:1.25;text-align:center;color:#0B2D6B;margin:6px 0 8px}
#page h3{font-size:20px;color:#c0392b;margin:20px 0 6px}
#page p{margin:8px 0}
#page ul{margin:8px 0;padding-left:22px}
#page li{margin:6px 0}
#page table{border-collapse:collapse;width:100%;margin:12px 0;font-size:17px}
#page th,#page td{border:1px solid #b9c6e4;padding:8px 10px;text-align:left;vertical-align:top}
#page th{background:#e8eefc;color:#0B2D6B}
#page .box{background:#fdf3d7;border:1px solid #e8cf8a;border-radius:10px;padding:10px 14px;margin:12px 0}
#page .foot{margin-top:22px;padding-top:10px;border-top:1px solid #d8deee;font-size:14px;color:#5a6a8a;text-align:center}
.nav{position:fixed;left:0;right:0;bottom:0;padding:6px 10px calc(8px + env(safe-area-inset-bottom));background:rgba(7,29,71,.88);backdrop-filter:blur(8px);z-index:50}
.nav .row{display:flex;align-items:center;justify-content:center;gap:8px;max-width:640px;margin:0 auto}
.nav button{padding:10px 16px;font-size:15px;font-weight:600;border:0;border-radius:10px;background:#243e93;color:#fff;cursor:pointer;min-height:44px}
.nav button:disabled{opacity:.35}
#pg{font-size:14px;min-width:86px;text-align:center}
#slider{width:min(640px,100%);display:block;margin:0 auto 2px;height:22px}
@media(max-width:700px){#page{font-size:18px;padding:18px 16px 26px}#page h1{font-size:24px}.nav button{flex:1}}
</style></head><body>
<div id="stage"><div id="page"></div></div>
<div class="nav">
<input id="slider" type="range" min="1" max="14" value="1" aria-label="Chọn trang">
<div class="row">
<button id="prev" onclick="move(-1)">◀ Trước</button>
<span id="pg"></span>
<button id="next" onclick="move(1)">Sau ▶</button>
</div></div>
<script>
const PAGES=__PAGES__;
let cur=0;
const page=document.getElementById('page');
function render(){
  page.innerHTML=PAGES[cur]+'<div class="foot">Biên soạn theo Quyết định 272/QĐ-ĐHKT ngày 22/4/2026</div>';
  page.scrollTop=0;
  document.getElementById('pg').textContent='Trang '+(cur+1)+' / 14';
  document.getElementById('slider').value=cur+1;
  document.getElementById('prev').disabled=cur===0;
  document.getElementById('next').disabled=cur===13;
}
function move(d){cur=Math.max(0,Math.min(13,cur+d));render()}
document.getElementById('slider').addEventListener('input',e=>{cur=e.target.value-1;render()});
addEventListener('keydown',e=>{if(e.key==='ArrowRight')move(1);if(e.key==='ArrowLeft')move(-1)});
let tx=null;
page.addEventListener('touchstart',e=>{tx=e.touches[0].clientX},{passive:true});
page.addEventListener('touchend',e=>{if(tx===null)return;const dx=e.changedTouches[0].clientX-tx;tx=null;if(dx<-70)move(1);else if(dx>70)move(-1)},{passive:true});
render();
</script></body></html>'''
open('index.html','w').write(template.replace('__PAGES__',json.dumps(html_pages,ensure_ascii=False)))
print('ok', [len(x) for x in html_pages])
