import sys,re,html,requests,urllib3
urllib3.disable_warnings()
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept-Language":"en-US,en;q=0.9"}
def run(q,n=10):
    r=requests.get("https://www.bing.com/search",params={"q":q,"count":30},headers=H,verify=False,timeout=30)
    blocks=re.findall(r'<li class="b_algo".{0,5000}?</li>',r.text,re.S)
    out=[]
    for b in blocks:
        ti=re.search(r'<h2[^>]*>(.*?)</h2>',b,re.S)
        ci=re.search(r'<cite[^>]*>(.*?)</cite>',b,re.S)
        sn=re.search(r'class="b_caption".*?<p[^>]*>(.*?)</p>',b,re.S)
        out.append((html.unescape(re.sub('<[^>]+>','',ti.group(1))).strip() if ti else "",
                    html.unescape(re.sub('<[^>]+>','',ci.group(1))).strip() if ci else "",
                    html.unescape(re.sub('<[^>]+>','',sn.group(1))).strip()[:180] if sn else ""))
    return out[:n]
if __name__=="__main__":
    for q in sys.argv[1:]:
        print("="*10,q)
        for t,u,s in run(q):
            print(f"- {t}\n  {u}\n  {s}")
