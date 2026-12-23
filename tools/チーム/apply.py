# 検品の結果（kenpin/<グループ>.json）を index.html に入れる。
# 使い方： python3 apply.py --dry G01_呼吸A   … 件数と、重さ A・B の「採る」、要相談を出すだけ
#          python3 apply.py --write G01_呼吸A … 「採る」を index.html に入れ、記録（applied.jsonl・marks.json・ask.jsonl）に足す
import json,sys,os,re
ROOT='/home/claude/icu-tool/index.html'; T='/home/claude/work/team/triage'
mode=sys.argv[1]; groups=sys.argv[2:]
s=open(ROOT,encoding='utf-8').read()
def esc(t): return t.replace('\\','\\\\').replace("'","\\'")
marks=json.load(open(T+'/marks.json')) if os.path.exists(T+'/marks.json') else {}
tot={'採る':0,'採らない':0,'要相談':0,'入った':0,'入らず':0}
for g in groups:
    d=json.load(open(f'/home/claude/work/team/kenpin/{g}.json'))
    print('=====',g)
    for it in d['items']:
        ds=it.get('decisions',[]); c={}
        for x in ds: c[x['verdict']]=c.get(x['verdict'],0)+1
        print(f"## {it['id']} {c} 印{'○' if it.get('mark_ok') else '×'}")
        for x in ds:
            v=x['verdict']; tot[v]=tot.get(v,0)+1
            if v=='採る':
                a=x['app_text']; b=x['final_text'].strip()
                cands=[a,esc(a)]
                hit=[k for k in cands if s.count("'"+k+"'")==1]
                if not hit: hit=[k for k in cands if s.count(k)==1]
                if x.get('severity') in('A','B') or mode=='--dry-all':
                    print(f" - [{x.get('severity')}] L{x.get('line')} 採る")
                    print('     APP:',a[:200]); print('     NEW:',b[:420]); print('     WHY:',(x.get('reason') or '')[:200])
                if not hit or a==b or '\n' in b:
                    tot['入らず']+=1; print(f" ! 入らず L{x.get('line')}（本文に同じ行が {s.count(a)} か所）:",a[:80])
                    if mode=='--write': open(T+'/skipped.jsonl','a').write(json.dumps({'g':g,'id':it['id'],**x},ensure_ascii=False)+'\n')
                    continue
                if mode=='--write':
                    s=s.replace(hit[0],esc(b) if ("'"+hit[0]+"'") in s else b); tot['入った']+=1
                    open(T+'/applied.jsonl','a').write(json.dumps({'g':g,'id':it['id'],'line':x.get('line'),'sev':x.get('severity'),'old':a,'new':b,'src':x.get('source',''),'why':x.get('reason','')},ensure_ascii=False)+'\n')
            elif v=='要相談':
                print(f" - [{x.get('severity')}] L{x.get('line')} 要相談:",(x.get('question') or '')[:300]); print('     APP:',x['app_text'][:160])
                if mode=='--write': open(T+'/ask.jsonl','a').write(json.dumps({'g':g,'id':it['id'],**x},ensure_ascii=False)+'\n')
        if it.get('mark_ok'): marks[it['id']]=[it.get('verified_scope','').strip(),it.get('not_verified','').strip()]
    for e in d.get('extra',[]): print(' extra:',str(e)[:300])
print(tot)
if mode=='--write':
    open(ROOT,'w',encoding='utf-8').write(s); json.dump(marks,open(T+'/marks.json','w'),ensure_ascii=False,indent=1); print('書いた')
