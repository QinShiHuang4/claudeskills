#!/usr/bin/env python3
"""Builds translated copies of the English site in docs/ into docs/<lang>/.
English pages in docs/ are the source. Translations live in i18n/<lang>.json as
{"0": "...", "1": "..."} aligned to i18n/en.json. Run: python3 i18n/build.py"""
import json,re,os,html
import fonts
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));DOCS=os.path.join(ROOT,'docs');I=os.path.join(ROOT,'i18n')
PAGES=['index.html','404.html','contact/index.html','delete-account/index.html','privacy/index.html','terms/index.html','child-safety/index.html','free-dating-app/index.html','safe-dating/index.html']
ROUTES=['/privacy/','/terms/','/contact/','/delete-account/','/child-safety/','/free-dating-app/','/safe-dating/']
ASIA=['en','zh','zh-hant','ja','ko','vi','th']
LIMITED={'free-dating-app/index.html':ASIA,'safe-dating/index.html':ASIA}  # pages offered in some languages only
LIMITED_ROUTES={'/free-dating-app/':ASIA,'/safe-dating/':ASIA}
ATTR=('alt','aria-label','placeholder','data-ok','data-mail')
JS=["This opens your email app with your request filled in. Just press send.","Your email app should open with the request filled in. If it doesn’t, email","We couldn’t send that. Check your connection and try again, or email","Language"]
SKIP={'Meet Bundle - Dating & Social','bundle','Bundle','Meet Bundle','App Store','Google Play','support@meetbundle.com','Meet Bundle ·','NCMEC CyberTipline','INHOPE'}
LANGS={ # code: (native name, dir, font family param for i18n/fonts.py, head font, body font, og locale)
 'en':('English','ltr','','',"",'en_US'),
 'he':('עברית','rtl','Heebo:wght@400;500;700;800','Heebo','Heebo','he_IL'),
 'ar':('العربية','rtl','Noto+Kufi+Arabic:wght@600;800&family=Noto+Sans+Arabic:wght@400;500;600','Noto Kufi Arabic','Noto Sans Arabic','ar_AR'),
 'ru':('Русский','ltr','Manrope:wght@400;500;600;800','Manrope','Manrope','ru_RU'),
 'uk':('Українська','ltr','Manrope:wght@400;500;600;800','Manrope','Manrope','uk_UA'),
 'de':('Deutsch','ltr','','','','de_DE'),'fr':('Français','ltr','','','','fr_FR'),'es':('Español','ltr','','','','es_ES'),
 'pt':('Português','ltr','','','','pt_BR'),'it':('Italiano','ltr','','','','it_IT'),'nl':('Nederlands','ltr','','','','nl_NL'),
 'zh':('简体中文','ltr','Noto+Sans+SC:wght@400;500;700;900','Noto Sans SC','Noto Sans SC','zh_CN'),
 'zh-hant':('繁體中文','ltr','Noto+Sans+TC:wght@400;500;700;900','Noto Sans TC','Noto Sans TC','zh_TW'),
 'ko':('한국어','ltr','Noto+Sans+KR:wght@400;500;700;900','Noto Sans KR','Noto Sans KR','ko_KR'),
 'ja':('日本語','ltr','Noto+Sans+JP:wght@400;500;700;900','Noto Sans JP','Noto Sans JP','ja_JP'),
 'vi':('Tiếng Việt','ltr','Be+Vietnam+Pro:wght@400;500;600;800','Be Vietnam Pro','Be Vietnam Pro','vi_VN'),
 'th':('ไทย','ltr','Noto+Sans+Thai:wght@400;500;600;800','Noto Sans Thai','Noto Sans Thai','th_TH')}
HREFLANG={'zh':'zh-Hans','zh-hant':'zh-Hant','pt':'pt'}
# Homepage <title> and app alternateName per language. en and th match the store app names (store-listing/listing.json
# in meetbundle-marketing); the rest are "Meet Bundle - <dating app>" in that language.
HOME_TITLE={'en':'Meet Bundle - Dating & Social','th':'Meet Bundle - หาคู่ แชต เดต',
 'he':'Meet Bundle - אפליקציית היכרויות','ar':'Meet Bundle - تطبيق مواعدة','ru':'Meet Bundle - приложение для знакомств',
 'uk':'Meet Bundle - застосунок для знайомств','de':'Meet Bundle - Dating-App','fr':'Meet Bundle - appli de rencontre',
 'es':'Meet Bundle - app de citas','pt':'Meet Bundle - app de namoro','it':'Meet Bundle - app di incontri',
 'nl':'Meet Bundle - dating-app','zh':'Meet Bundle - 约会交友App','zh-hant':'Meet Bundle - 約會交友App',
 'ko':'Meet Bundle - 데이팅 앱','ja':'Meet Bundle - マッチングアプリ','vi':'Meet Bundle - Ứng dụng hẹn hò'}
PLAY_URL='https://play.google.com/store/apps/details?id=com.meetbundle.app'
FAQ=[('Is Meet Bundle free?',['Yes. Meet Bundle is currently subscription-free, with no payments. You can create a profile, meet people, match and chat without paying.']),
('What is a Spark?',['A Spark is a Like with a short message, so the other person reads your words before they decide.']),
('What’s the difference between a Wink, a Like and a Spark?',['A Wink is a light hello. A Like says you’re interested, and if they like you back, it’s a match. A Spark is a Like with a message.']),
('Is Meet Bundle safe?',['Every photo is reviewed before anyone sees it, new profiles start under review, and you can block or report anyone from their profile or chat.']),
('Who can join Meet Bundle?',['Meet Bundle is for adults 18 and over. Everyone gives a date of birth when they sign up.']),
('Can people see my exact location?',['No. Others see your city, never your exact location.']),
('How do I delete my account?',['In the app, go to Profile, then Settings, then Account details, and tap Delete account.','You can also request deletion on our website.'])]
def brand(out):
  # Trademark rule: formal brand mentions read 'Meet Bundle'
  fix=lambda t:re.sub(r'(?<!Meet )\bBundle\b','Meet Bundle',t)
  parts=re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<svg\b.*?</svg>)',out,flags=re.S)
  for i in range(0,len(parts),2):  # every visible text and attribute outside scripts/app mockups
    parts[i]=re.sub(r'(^|>)([^<]+)',lambda m:m[1]+fix(m[2]),parts[i])
    parts[i]=re.sub(r'\b(alt|aria-label|placeholder|data-ok|data-mail|content|title)="([^"]*)"',lambda m:m[1]+'="'+fix(m[2])+'"',parts[i])
  out=''.join(parts)
  out=re.sub(r'(<meta (?:name="description"|property="og:title"|property="og:description"|property="og:site_name"|property="og:image:alt") content=")([^"]*)(")',lambda m:m[1]+fix(m[2])+m[3],out)
  return out
def jsonld(code,M,desc):
  t=lambda x:M.get(x,x)
  home='https://meetbundle.com'+('/' if code=='en' else '/'+code+'/')
  lang=HREFLANG.get(code,code)
  g=[{'@type':'Organization','@id':'https://meetbundle.com/#org','name':'Meet Bundle','url':'https://meetbundle.com/','logo':'https://meetbundle.com/icon-512.png','email':'support@meetbundle.com','contactPoint':{'@type':'ContactPoint','contactType':'customer support','email':'support@meetbundle.com'},'sameAs':[PLAY_URL]},
   {'@type':'WebSite','@id':'https://meetbundle.com/#website','name':'Meet Bundle','url':'https://meetbundle.com/','publisher':{'@id':'https://meetbundle.com/#org'},'inLanguage':[HREFLANG.get(c,c) for c in LANGS]},
   {'@type':'MobileApplication','name':'Meet Bundle','alternateName':HOME_TITLE[code],'operatingSystem':'Android','applicationCategory':'LifestyleApplication','applicationSubCategory':'Dating','description':re.sub(r'(?<!Meet )\bBundle\b','Meet Bundle',desc),'url':home,'inLanguage':lang,'image':'https://meetbundle.com/og.png','downloadUrl':PLAY_URL,'installUrl':PLAY_URL,'publisher':{'@id':'https://meetbundle.com/#org'},'offers':{'@type':'Offer','price':'0','priceCurrency':'USD'}},
   {'@type':'FAQPage','inLanguage':lang,'mainEntity':[{'@type':'Question','name':t(q),'acceptedAnswer':{'@type':'Answer','text':' '.join(t(a) for a in ans)}} for q,ans in FAQ]}]
  return '<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':g},ensure_ascii=False).replace('</','<\\/')+'</script>'
SW=('<!--i18n--><label class="langsw"><span class="sr">%LABEL%</span>'
 '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3Z"/></g></svg>'
 '<select onchange="bundleLang(this.value)">%OPTS%</select></label>'
 '<script>function bundleLang(v){try{localStorage.setItem(\'bundle-lang\',v)}catch(e){}var p=location.pathname.replace(/^\\/(%RE%)(?=\\/)/,\'\');p=\'/\'+p.replace(/^[\\/\\\\]+/,\'\');if(window.PAGE_LANGS&&PAGE_LANGS.indexOf(v)<0)p=\'/\';location.href=(v===\'en\'?\'\':\'/\'+v)+p+location.hash}</script>'
 '<style>.langsw{position:relative;display:inline-flex;align-items:center;gap:6px;color:inherit;min-height:44px;padding:0 8px}.langsw select{background:transparent;color:inherit;border:1px solid currentColor;border-radius:999px;padding:6px 10px;font:inherit;font-size:14px;min-height:36px;opacity:.85}.langsw select option{color:#000}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}</style><!--/i18n-->')
class X(HTMLParser):
  def __init__(s):super().__init__();s.skip=0;s.out=[]
  def handle_starttag(s,t,a):
    if t in('script','style','svg'):s.skip+=1
    d=dict(a)
    for k in ATTR:
      if d.get(k) and re.search('[A-Za-z]',d[k]):s.out.append(d[k])
    if t=='meta' and (d.get('name')=='description' or d.get('property') in('og:title','og:description','og:image:alt')):s.out.append(d['content'])
  def handle_endtag(s,t):
    if t in('script','style','svg'):s.skip-=1
  def handle_data(s,d):
    if not s.skip and d.strip() and re.search('[A-Za-z]',d):s.out.append(d.strip())
def extract():
  out=[]
  for f in PAGES:
    p=X();p.feed(re.sub(r'<!--i18n-->.*?<!--/i18n-->','',open(os.path.join(DOCS,f)).read(),flags=re.S));out+=p.out
  u=[x for x in dict.fromkeys(out+JS) if x not in SKIP]
  return u
# Homepage extras per language: localized store screenshots (docs/img/screens/<code>/) and the
# strings drawn inside the live phone mockups (the page's last <script>, which translate() skips).
MOCKUP={'th':[
 ('Tel Aviv, Israel · About 3 km away','กรุงเทพฯ · ห่างไปประมาณ 3 กม.'),
 ('>Tel Aviv<','>กรุงเทพฯ<'),
 ("[['Discover','compass'],['Likes','heart-o'],['Matches','chats'],['Profile','user']]","[['ค้นพบ','compass'],['ถูกใจคุณ','heart-o'],['แมตช์','chats'],['โปรไฟล์','user']]"),
 ('<div class="vp">View profile</div>','<div class="vp">ดูโปรไฟล์</div>'),
 ('60% · Shared interests','60% · ความสนใจที่ตรงกัน'),
 ('<b>Maya sent you a Spark</b>','<b>Maya ส่ง Spark ถึงคุณ</b>'),
 ('“Okay, that crater view…”','“วิวทะเลหมอกในรูปนั้นสวยมาก…”'),
 ('A little more personal.','เป็นส่วนตัวขึ้นอีกนิด'),
 ('“Okay, that crater view is unreal. Mitzpe Ramon?”','“วิวทะเลหมอกในรูปนั้นสวยมาก <span style="white-space:nowrap">ดอยอินทนนท์ใช่ไหม?”</span>'),
 ('</svg>Like back</div>','</svg>กด Like กลับ</div>'),
 ('<div class="rm">Remove</div>','<div class="rm">ลบ</div>'),
 ("<h4>It's a match!</h4><p>You and Maya liked each other.</p><div class=\"cta\">Say hello</div><div class=\"later\">Keep browsing</div>",
  '<h4>แมตช์แล้ว!</h4><p>คุณกับ Maya ถูกใจกันและกัน</p><div class="cta">ทักทายเลย</div><div class="later">เลื่อนดูต่อ</div>')]}
def localize_home(out,code):
  if os.path.isdir(os.path.join(DOCS,'img','screens',code)):out=out.replace('src="/img/screens/',f'src="/img/screens/{code}/')
  pairs=MOCKUP.get(code)
  if not pairs:return out
  i=out.rfind('<script>');head,tail=out[:i],out[i:]
  for a,b in pairs:
    if a not in tail:raise SystemExit(f'{code} mockup string not found in index.html: {a}')
    tail=tail.replace(a,b)
  return head+tail
def url(code,path):return path if code=='en' else '/'+code+path
def translate(src,M):
  parts=re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<svg\b.*?</svg>)',src,flags=re.S)
  for i in range(0,len(parts),2):
    p=parts[i]
    p=re.sub(r'(^|>)(\s*)([^<]+?)(\s*)(?=<|$)',lambda m:m[1]+m[2]+(html.escape(M[html.unescape(m[3])],quote=False) if html.unescape(m[3]) in M else m[3])+m[4],p)
    p=re.sub(r'\b(alt|aria-label|placeholder|data-ok|data-mail|content)="([^"]*)"',lambda m:m[1]+'="'+(html.escape(M[html.unescape(m[2])]) if html.unescape(m[2]) in M else m[2])+'"',p)
    parts[i]=p
  return ''.join(parts)
def page_path(f):return '/' if f=='index.html' else ('/404.html' if f=='404.html' else '/'+f[:-len('index.html')])
def build():
  import subprocess,sys;subprocess.run([sys.executable,os.path.join(I,'zh_hant.py')],check=True)  # Traditional Chinese follows Simplified
  cur=extract();ef=os.path.join(I,'en.json')
  prev=json.load(open(ef)) if os.path.exists(ef) else []
  en=prev+[x for x in cur if x not in prev]  # stable order: new strings are appended
  json.dump(en,open(ef,'w'),ensure_ascii=False,indent=0)
  avail=['en']+[c for c in LANGS if c!='en' and os.path.exists(os.path.join(I,c+'.json'))]
  opts=''.join(f'<option value="{c}">{LANGS[c][0]}</option>' for c in avail)
  for code in avail:
    if code!='en':
      T=json.load(open(os.path.join(I,code+'.json')))
      if isinstance(T,list):
        fx=lambda t:re.sub(r'(?<!Meet )\bBundle\b','Meet Bundle',t)
        for i in range(len(T),len(en)):  # auto-derive trademark variants of existing strings
          j=next((j for j in range(len(T)) if fx(en[j])==en[i] and en[j]!=en[i] and T[j]),None)
          T.append(fx(T[j]) if j is not None else '')
        T={str(i):v for i,v in enumerate(T)}
      M={e:T[str(k)] for k,e in enumerate(en) if str(k) in T and T[str(k)].strip()}
    for f in PAGES:
      pl=[c for c in avail if c in LIMITED.get(f,avail)]
      if code not in pl:continue
      src=open(os.path.join(DOCS,f)).read()
      src=re.sub(r'\n?<!--i18n-->.*?<!--/i18n-->(?:\n(?=</head>))?','',src,flags=re.S)  # strip previous injections on en, incl. the newline the head block adds before </head>, so rebuilds are idempotent
      if code!='en':
        px=X();px.feed(src);need=[x for x in dict.fromkeys(px.out) if x not in SKIP and x not in M]
        if need:raise SystemExit(f'{code}: {f} needs translations for {len(need)} strings, e.g. {need[:3]}')
      pp=page_path(f)
      name,d,fam,hf,bf,loc=LANGS[code]
      alt='' if f=='404.html' else ''.join(f'<link rel="alternate" hreflang="{HREFLANG.get(c,c)}" href="https://meetbundle.com{url(c,pp)}">' for c in pl)+f'<link rel="alternate" hreflang="x-default" href="https://meetbundle.com{pp}">'
      det='' if code!='en' else '<script>(function(){try{var s=localStorage.getItem("bundle-lang");if(s)return}catch(e){}var A=%s,L=(navigator.languages||[navigator.language||""]);for(var i=0;i<L.length;i++){var l=(L[i]||"").toLowerCase(),c=l.split("-")[0];if(c==="iw")c="he";if(c==="zh"&&/-(tw|hk|mo|hant)/.test(l))c="zh-hant";if(c==="en")return;if(A.indexOf(c)>-1){location.replace("/"+c+location.pathname+location.search+location.hash);return}}})();</script>'%json.dumps([c for c in pl if c!='en'])
      font=''
      if fam:font=f'<link rel="stylesheet" href="{fonts.href(fam)}"><style>:root{{--head:"{hf}",system-ui,sans-serif!important;--body:"{bf}",system-ui,sans-serif!important}}body,h1,h2,h3,.hd h1,.eyebrow,.btn,input,select,textarea{{font-family:var(--body)}}h1,h2,h3{{font-family:var(--head)}}</style>'
      if code=='ko':font+='<style>body{word-break:keep-all;overflow-wrap:break-word}</style>'
      rtl='<style>[dir=rtl] .phone,[dir=rtl] .shot-img{direction:ltr}[dir=rtl] ol.steps,[dir=rtl] ul{padding-inline-start:20px;padding-left:0}[dir=rtl] #prev svg{transform:scaleX(-1)}[dir=rtl] #next svg{transform:none!important}[dir=rtl] .h2,[dir=rtl] h1,[dir=rtl] h2{letter-spacing:0}</style>' if d=='rtl' else ''
      i18njs='' if code=='en' else '<script>window.I18N=%s</script>'%json.dumps({k:M.get(k,k) for k in JS},ensure_ascii=False)
      desc=html.unescape(re.search(r'<meta name="description" content="([^"]*)"',src)[1])
      ld='' if f!='index.html' else jsonld(code,({} if code=='en' else M),(desc if code=='en' else M[desc]))
      head_inj=f'\n<!--i18n-->{alt}{det}{font}{rtl}{i18njs}{ld}<!--/i18n-->'
      sel=opts.replace('value="%s"'%code,'value="%s" selected'%code)
      langre='|'.join(c for c in avail if c!='en')
      label='Language' if code=='en' else M.get('Language','Language')
      sw=SW.replace('%LABEL%',label).replace('%RE%',langre).replace('%OPTS%',sel)
      if f in LIMITED:sw=sw.replace('<!--i18n-->','<!--i18n--><script>window.PAGE_LANGS=%s</script>'%json.dumps(pl),1)
      out=src
      if code!='en':
        out=translate(out,M)
        if f=='index.html':out=localize_home(out,code)
        out=out.replace('<html lang="en">',f'<html lang="{HREFLANG.get(code,code)}" dir="{d}">')
        if '<html' not in out[:200]:out=out
        for r in ROUTES:out=out.replace(f'href="{r}"',f'href="/{code}{r}"').replace(f'href="https://meetbundle.com{r}"',f'href="https://meetbundle.com/{code}{r}"')
        out=out.replace('href="/"',f'href="/{code}/"').replace('href="/#',f'href="/{code}/#').replace('href="#download"','href="#download"')
        out=out.replace('<link rel="canonical" href="https://meetbundle.com/">',f'<link rel="canonical" href="https://meetbundle.com/{code}/">').replace('content="https://meetbundle.com/"',f'content="https://meetbundle.com/{code}/"')
        out=re.sub(r'<meta property="og:url" content="https://meetbundle.com(/[^"]*)">',lambda m:f'<meta property="og:url" content="https://meetbundle.com{m[1] if m[1].startswith("/"+code+"/") else "/"+code+m[1]}">',out)
        out=out.replace('<meta property="og:type"',f'<meta property="og:locale" content="{loc}">\n<meta property="og:type"',1)
        out=out.replace('<meta name="robots" content="noindex">','<meta name="robots" content="noindex">')
      out=brand(out.replace('<meta property="og:site_name" content="Bundle">','<meta property="og:site_name" content="Meet Bundle">'))
      if code=='de':out=out.replace('Meet Bundle-','Meet-Bundle-')
      if f=='index.html':out=re.sub(r'<title>.*?</title>',lambda m:'<title>'+html.escape(HOME_TITLE[code],quote=False)+'</title>',out,count=1)
      if f=='404.html':out=re.sub(r'<link rel="canonical"[^>]*>\n?','',out)
      if f in LIMITED:  # FAQ + breadcrumb structured data from the page itself
        qs=[(html.unescape(re.sub('<[^>]+>','',a)),html.unescape(re.sub('<[^>]+>','',b))) for a,b in re.findall(r'<details class="qa"><summary>(.*?)</summary><p>(.*?)</p>',out)]
        cr=html.unescape(re.sub('<[^>]+>','',re.search(r'<nav class="crumbs".*?<span>(.*?)</span></nav>',out,re.S)[1]))
        lang=HREFLANG.get(code,code)
        g=[{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Meet Bundle','item':'https://meetbundle.com'+url(code,'/')},{'@type':'ListItem','position':2,'name':cr,'item':'https://meetbundle.com'+url(code,pp)}]},
           {'@type':'FAQPage','inLanguage':lang,'mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in qs]}]
        head_inj=head_inj.replace('<!--/i18n-->','<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':g},ensure_ascii=False).replace('</','<\\/')+'</script><!--/i18n-->')
      if code in ASIA:  # footer links to the Asia landing pages
        lk=''.join(f'<a href="{url(code,r)}">{(t if code=="en" else M.get(t,t))}</a>' for t,r in [('Free dating app','/free-dating-app/'),('Safe dating','/safe-dating/')])
        out=re.sub(r'(<footer>.*?child-safety/">[^<]*</a>)',lambda m:m[1]+'<!--i18n-->'+lk+'<!--/i18n-->',out,count=1,flags=re.S)
      # inject head + switcher
      out=out.replace('</head>',head_inj+'\n</head>',1) if '</head>' in out else out.replace('</title>','</title>'+head_inj,1)
      out=re.sub(r'(<footer>.*?)(</div></footer>)',lambda m:m[1]+sw+m[2],out,count=1,flags=re.S)
      dst=os.path.join(DOCS,f) if code=='en' else os.path.join(DOCS,code,f)
      os.makedirs(os.path.dirname(dst),exist_ok=True)
      if code=='en':open(dst,'w').write(out)
      else:open(dst,'w').write(out)
  # sitemap
  sm=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
  for pp in ['/']+ROUTES:
    pl=[c for c in avail if c in LIMITED_ROUTES.get(pp,avail)]
    for c in pl:
      sm.append(f'  <url><loc>https://meetbundle.com{url(c,pp)}</loc>'+''.join(f'<xhtml:link rel="alternate" hreflang="{HREFLANG.get(o,o)}" href="https://meetbundle.com{url(o,pp)}"/>' for o in pl)+'</url>')
  sm.append('</urlset>');open(os.path.join(DOCS,'sitemap.xml'),'w').write('\n'.join(sm)+'\n')
  print('built',avail,len(en),'strings')
if __name__=='__main__':build()
