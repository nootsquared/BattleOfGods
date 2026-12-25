import subprocess,re,sys,time,html
for q in [a.replace(" ","+") for a in sys.argv[1:]]:
    h=subprocess.run(["C:/Windows/System32/curl.exe","-sSL","--http1.1","--max-time","20",f"https://freesound.org/search/?q={q}&f=license%3A%22Creative+Commons+0%22"],capture_output=True).stdout.decode("utf8","ignore"); print("==",q)
    for b in re.split(r'class="bw-player"',h)[1:]:
        g=lambda k:(re.search(k+r'="([^"]*)"',b) or [0,""])[1]
        if float(g("data-duration") or 99)<float(__import__("os").environ.get("MX","9")): print(g("data-sound-id"),g("data-user-id"),g("data-username"),"|",html.unescape(g("data-title")),"|",g("data-duration")[:5],"| dl",g("data-num-downloads"))
    time.sleep(1)
