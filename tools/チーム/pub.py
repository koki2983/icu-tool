# marks.json の項目に「AI が照合」の印を付ける（何度回しても同じ結果になる）。出力：印を付けた ID（verhash --only 用）
import json,re
p='/home/claude/icu-tool/index.html'; s=open(p,encoding='utf-8').read()
m=json.load(open('/home/claude/work/team/triage/marks.json'))
def q(t): return t.replace('\\','\\\\').replace("'","\\'")
def fin(t):
    t=t.strip()
    return t if t.endswith(('。','ます','した','です')) else t+'。'
rows=[]
for k,(a,b) in m.items():
    d=fin(a).rstrip('。')+'。'+fin(b).rstrip('。')+'。同じ日に、照合した本人ではない Claude（検品役）が、食い違いと直す案を原本で確かめ直しました'
    rows.append(f"   {k}:[1,D6,'{q(d)}']")
blk="  /* 2026-12-24：印のなかった項目を、AI（照合役）が原本と 1 行ずつ見比べた（小山田の依頼）。見比べたのは、ここに書いた範囲だけ */\n  /*M6*/const D6='2026-12-24';\n  Object.assign(VER,{\n"+",\n".join(rows)+"\n  });/*M6end*/\n"
if '/*M6*/' in s:
    i=s.index("  /* 2026-12-24：印のなかった項目を"); j=s.index("/*M6end*/\n")+len("/*M6end*/\n"); s=s[:i]+blk+s[j:]
else:
    a="  const LV=[['原本と未照合'"; assert s.count(a)==1; s=s.replace(a,blk+a)
open(p,'w',encoding='utf-8').write(s); print(','.join(m.keys()))
