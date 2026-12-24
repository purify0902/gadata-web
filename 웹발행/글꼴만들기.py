import sys,os,re,html
sys.path.insert(0,'/tmp/s/ja/lib')
from fontTools import subset
from fontTools.ttLib import TTFont
D='/mnt/project-files/가닿다 웹페이지/';s=open(D+'index.html').read()
t=re.sub(r'<svg.*?</svg>|<style>.*?</style>','',s,flags=re.S)
ch=set(''.join(open(D+'웹발행/'+x).read() for x in ('site.js','build.py','공통/404.html')))|set(html.unescape(t))|set(map(chr,range(32,127)))|set('·…“”‘’–—→←↑©₩, ')
P='/tmp/s/pt/package/dist/public/static/Pretendard-%s.otf'
os.makedirs(D+'fonts',exist_ok=True)
for src,out in [('gr.ttf','GowunBatang-400'),('gb.ttf','GowunBatang-700'),(P%'Medium','Pretendard-500'),(P%'SemiBold','Pretendard-600'),(P%'Bold','Pretendard-700')]:
    o=subset.Options();o.flavor='woff2';o.layout_features=['*'] if 'Gowun' in out else ['kern','liga','calt','ccmp','mark','mkmk','locl']
    f=subset.load_font(src,o);miss=[c for c in ch if ord(c)>31 and ord(c) not in f.getBestCmap() and c.strip()]
    z=subset.Subsetter(o);z.populate(unicodes=[ord(c) for c in ch]);z.subset(f);subset.save_font(f,D+f'fonts/{out}.woff2',o)
    print(out,os.path.getsize(D+f'fonts/{out}.woff2'),miss)
import base64
css='/* 글꼴: 이 사이트에 쓰인 글자만 담았습니다. 문구에 새 글자가 생기면 다시 만들어야 합니다. Pretendard와 고운바탕 모두 OFL 무료 글꼴입니다. */\n'
for fam,w in [('Gowun Batang',400),('Gowun Batang',700),('Pretendard',500),('Pretendard',600),('Pretendard',700)]:
    b=base64.b64encode(open(D+f"fonts/{fam.replace(' ','')}-{w}.woff2",'rb').read()).decode()
    css+=f"@font-face{{font-family:'{fam}';font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{b}) format('woff2')}}\n"
open(D+'fonts.css','w').write(css);print(len(css))
