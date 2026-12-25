import re,sys,html
h=open(sys.argv[1],encoding="utf8",errors="ignore").read()
for m in re.finditer(r'href="/m/([\w-]+)"(.{0,900})',h,re.S):
    t=re.sub(r"<[^>]+>"," ",m[2]); print(m[1],"|",re.sub(r"\s+"," ",html.unescape(t))[:120],"|",(re.search(r"static.poly.pizza/([\w-]+)\.webp",m[2]) or [0,""])[1])
