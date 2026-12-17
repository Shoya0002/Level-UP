import subprocess, re, glob, os
bad=0
for fn in sorted(glob.glob("canvas/project/R-E9-*.dc.html")):
    h=open(fn,encoding="utf-8").read()
    m=re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>',h,re.S)
    js="class DCLogic{}\n"+m.group(1)
    open("_c.js","w",encoding="utf-8").write(js)
    r=subprocess.run(["node","--check","_c.js"],capture_output=True,text=True)
    print(os.path.basename(fn), "syntax", "ok" if r.returncode==0 else r.stderr[:300])
