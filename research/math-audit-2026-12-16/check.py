"""No network. Optional full scan: python check.py --repo . --output ledger.tsv"""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import gcd
from pathlib import Path
import json
import subprocess
import re

def exact_abc(n):
    # For epsilon=1/2 maximize (c/rad(abc)^(3/2))^2 using fractions.
    rad = [1]*(n+1)
    for p in range(2, n+1):
        if rad[p] == 1:
            for i in range(p, n+1, p):
                rad[i] *= p
    best, winners, count = F(0), [], 0
    for c in range(2,n+1):
        for a in range(1,c//2+1):
            b=c-a
            if gcd(a,b)!=1:
                continue
            count+=1
            q=F(c*c,(rad[a]*rad[b]*rad[c])**3)
            if q>best:
                best,winners=q,[]
            if q==best:
                winners.append((a,b,c))
    return best,winners,count

def scan(root,output):
    tracked=set(subprocess.check_output(["git","ls-tree","-rz","--name-only","HEAD","preprints","lean"],cwd=root).decode("utf8").split("\0"))
    def read(path):
        return (root/path).read_text(encoding="utf-8")
    manifest=read("lean/formalization.yaml")
    sources=set(re.findall(r"^    id: \.\./(preprints/.+?\.pdf)\s*$",manifest,re.M))
    entries=re.findall(r"^    - comparator_config: (\S+)\s+declaration: (\S+)\s+file: (\S+)",manifest,re.M)
    assert len(entries)==manifest.count("comparator_config:")
    cfg=defaultdict(set)
    missing=Counter()
    for path,decl,file in entries:
        info=json.loads(read("lean/"+path))
        challenge=info["challenge_module"].replace(".","/")+".lean"
        cfg[challenge].add(decl)
        missing['config-name']+=int(decl not in info['theorem_names'])
        missing['target']+=int('lean/'+challenge not in tracked)
        missing['proof-file']+=int('lean/'+file not in tracked)
    direct=defaultdict(set)
    for file in sorted(tracked):
        if file.startswith("lean/ComparatorChallenges/") and file.endswith(".json"):
            info=json.loads(read(file))
            if 'challenge_module' in info:
                direct[info["challenge_module"].replace(".","/")+".lean"].update(info["theorem_names"])
    fam={}
    papers=[]
    docs={}
    for line in read("CONTENTS.md").splitlines():
        if m:=re.search(r"\*\*(\d{3})\. (.*?)\*\*",line):
            f=m[1]
            assert f not in fam
            fam[f]=m[2]
            d=root/"lean"/"docs"/(f+".md")
            doc=d.read_text(encoding="utf8") if d.exists() else ""
            targets=set(re.findall(r"\(\.\./(ComparatorChallenges/[^#)]+\.lean)",doc))
            docs[f]=(set(re.findall(r"\(\.\./\.\./(preprints/.+?\.pdf)\)",doc)),targets)
        if m:=re.search(r"&emsp;.*\]\((preprints/.*?\.pdf)\)",line):
            papers.append((f,m[1]))
    paths={p for _,p in papers}
    print("families / rows / unique",len(fam),len(papers),len(paths))
    print("sources / in map / families with sources",len(sources),len(sources & paths),len({f for f,p in papers if p in sources}))
    print("families with scope papers / challenge links",sum(bool(t[0]) for t in docs.values()),sum(bool(t[1]) for t in docs.values()))
    matches=set().union(*(t[1] for t in docs.values()))
    print("manifest entries / target files / links with configs / unresolved",len(entries),len(cfg),len(matches & cfg.keys()),len(matches-cfg.keys()),dict(missing))
    print("all config files / names / matching targets",len(direct),sum(map(len,direct.values())),len(matches&direct.keys()),"docs without config",sorted(matches-direct.keys())[:5])
    out=["family\tpaper\tlisted_source\tlinked_in_scope\tfamily_yaml_decls\tfamily_config_names\treview_question"]
    for f,p in papers:
        assert p in tracked,p
        scope,targets=docs[f]
        count=len(set().union(*(cfg.get(t,set()) for t in targets)))
        config_count=len(set().union(*(direct.get(t,set()) for t in targets)))
        question="本稿与同族陈述的量词和依赖一致吗" if p in scope else "先独立提取主定理并核对证明依赖"
        for pat,hint in [
            ("[Cc]ounterexample|[Ff]ailure|[Dd]isproof","重建见证并逐一核对被反驳命题的前提"),
            ("[Aa]symptotic|[Ll]imit|[Dd]ensity","检验极限顺序和参数一致性"),
            ("[Cc]omplexity|[Aa]lgorithm|[Mm]ultiplication","固定计算模型并核算位复杂度与隐藏常数"),
            ("[Bb]ound|[Oo]ptimal|[Ss]harp","检验边界样例与常数有效性"),
            ("[Ee]xistence|[Uu]niqueness","检测空前提及唯一性所需等价关系"),
            ("[Tt]ensor|[Mm]onodromy|Mumford","核对具体张量或单值化引理是否包含在所列陈述中"),
            ("[Ss]chanuel","复数在有理数上的线性无关或局部指数收敛域是否满足"),
            ("[Dd]edekind-zeta","延拓存在性应另查并检验临界带定义"),
            ("[Vv]ojta","逐项有限与一致有界是否分开"),
            ("The-abc-","核算有效阈值的规模"),
        ]:
            if re.search(pat,p):
                question=hint
        out.append(f"{f}\t{p}\t{int(p in sources)}\t{int(p in scope)}\t{count}\t{config_count}\t{question}")
    others={p.split('/')[1] for p in tracked if p.startswith('preprints/')}-{p.split('/')[1] for p in paths}
    withdrawn={name for name in others if 'preprints/'+name+'/README.md' in tracked and
               b'withdrawal notice' in subprocess.check_output(
                   ['git','show','HEAD:preprints/'+name+'/README.md'],cwd=root).lower()}
    print("unmapped directories / withdrawal notices among them",len(others),len(withdrawn))
    print("withdrawals",sorted(withdrawn))
    print("source vs scope",Counter((r.split("\t")[2],r.split("\t")[3]) for r in out[1:]))
    print("special cases",[(f,sum(i==f for i,p in papers),sum(i==f and p in sources for i,p in papers),len(docs[f][0]),len(set().union(*(cfg.get(t,set()) for t in docs[f][1])))) for f in ('032','382','383','384')])
    if output:
        output.write_bytes(("\n".join(out)+"\n").encode())
    print("source-only",sorted(sources-paths))
    print("links missing in yaml",sorted(matches-cfg.keys())[:5])
    print("docs missing paper",[(k,v) for k,v in docs.items() if not v[0] and v[1]])
    print("direct config counts",len([p for p in tracked if p.startswith('lean/ComparatorChallenges/') and p.endswith('.json')]))
    print("family config stats",[(f,next(row for row in out if row.startswith(f)).split("\t")[4:6]) for f in ('032','382','383','384')])
    assert (len(fam),len(papers),len(paths),len(withdrawn))==(379,748,748,3)
    return out

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--repo",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    q,triples,total=exact_abc(1024)
    print("c <= 1024:",q,triples,total)
    assert (q,triples,total)==(F(2048,3375),[(3,125,128)],159482) and (1,1,2) in exact_abc(2)[1]
    if args.repo:
        scan(args.repo,args.output)
