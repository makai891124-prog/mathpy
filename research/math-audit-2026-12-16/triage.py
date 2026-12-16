"""Deterministic abstract-level triage, no correctness classification. Python 3.10."""
from collections import Counter
from pathlib import Path
import sys, re, csv, subprocess, json, html

root=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]) if len(sys.argv)>2 else Path.cwd()
out.mkdir(exist_ok=True,parents=True)
here=Path(__file__).resolve().parent
def lines(path):
    return (root/path).read_text(encoding="utf-8").splitlines()
def oid_map():
    raw=subprocess.check_output(["git","ls-tree","-rz","HEAD","preprints"],cwd=root)
    return {f.decode("utf8"):s.decode().split()[-1] for s,f in
            (rec.split(b"\t",1) for rec in raw.split(b"\0") if rec)}
def norm(x):
    return re.sub(r"\s+"," ",html.unescape(re.sub(r"</?[a-zA-Z][^>]{0,24}>","",x))).strip()
def write(name,rows):
    with (out/name).open("w",encoding="utf8",newline="") as f:
        csv.writer(f,delimiter="\t",lineterminator="\n").writerows(rows)

# Distinct tests can apply to one abstract. Keep the matched wording as evidence.
rules=[
 ("条件",r"\b(?:conditional on|assuming|provided that|under the assumption|if and only if|subject to)\b","将条件写进声明，正向与逆向分开核验"),
 ("例外",r"\b(?:except(?:ional)?|excluding|outside|almost all|density.one|up to finitely many)\b","固定例外集依赖并尝试边界点"),
 ("一致性",r"\b(?:uniform(?:ly)?|independent of|absolute constant)\b","先固定常数再改变参数，检查量词次序"),
 ("有效性",r"\b(?:explicit(?:ly)?|effective(?:ly)?|computable|algorithm(?:ic)?)\b","给具体输入输出，分开存在性、可算性和运行代价"),
 ("极限",r"\b(?:asymptotically|asymptotic|limit(?:ing)?|convergence|converges|infinite family)\b","控制余项及极限交换，核对起始尺度"),
 ("最优性",r"\b(?:optimal|sharp|tight|attained|best possible|matching lower bound)\b","匹配上下界的对象、归一化和参数范围"),
 ("复杂度",r"\b(?:randomized|deterministic|polynomial.time|circuit|lower bound|communication complexity)\b","锁定计算模型、随机性和最坏情况输入"),
 ("反例",r"\b(?:counterexample|disprove|refute|fails|negative answer)\w*\b","从原猜想列前提清单，独立重建见证"),
 ("特征",r"\b(?:characteristic|positive characteristic|residue characteristic|small primes)\b","单测特征 2、3 及证明中被除数的素因子"),
 ("同构",r"\b(?:isomorphi\w*|equivalen\w*|bijection|classification)\b","逐项验证逆映射、等价关系和自然性"),
 ("几何",r"\b(?:variet(?:y|ies)|schemes?|manifolds?|cohomology|cycles?)\b","逐项检查底域、光滑性与基变换"),
 ("算术",r"\b(?:rational points?|primes?|elliptic curves?|L-functions?|Diophantine|Galois)\b","分列局部条件、坏素数与全局结论"),
 ("分析",r"\b(?:operator|differential|norm|Hilbert space|solution|regularity)\b","核对定义域、解的类别与范数选取"),
 ("概率",r"\b(?:random|probability|stochastic|expectation|variance)\b","区分期望、典型情形与同时高概率"),
 ("组合",r"\b(?:graphs?|hypergraphs?|coloring|permutation|Ramsey|combinatorial)\b","先枚举小阶与退化对象，核对计数重数"),
 ("全称",r"\b(?:all|any|every|arbitrary|each)\b","先测最小非平凡实例，再检查归纳或推广条件")]
manual=dict(row.split(" ",1) for row in """
132 由有理假设清除分母后，须同时证明构造量非零且绝对值严格小于一；核对误差与公分母增长率
470 列出 Hodge 泛型与四元数除代数假设，检查特殊曲线及分裂代数是否被排除
1788 验证不可数补分支情形下局部延拓是否拼接为全局共形映射
2127 独立核对固定斜率 1、2、3 的尺度齐次性与截断常数，避免外推到斜率碰撞
2661 从有限张量退化核算插值开销，检查复域指数与有限尺寸运算次数的区别
3427 列出量词块和输入系数位长，检验计数层数是否依赖输入长度
3532 从逐叶不变到整个掠射环带的正则性提升需要一致估计，检查边界退化
3541 用圆与非圆椭圆做正控，检验正曲率和连续叶状结构分别在哪一步进入
4179 把循环行正交化为周期自相关方程，分列阶数 1、4 以及 Barker 非周期约束
4673 先枚举 Spin(4) 的两份 A1 权数据，隔离根格同余和张量不变量的作用
4925 分开点与边两种临界参数，核对有限盒估计能否交换临界极限和体积极限
5766 核对两个标点与环权重的归一化，并测试圆柱周期改变后六分之一指数的适用域
5775 将长度上下限和高度截断分别代入，检查对数幂损失在多尺度求和后是否可控
5820 核对条带穿越的起点归一化以及可比常数对高度的一致性
5838 区分固定端点与对端点求和的振幅，复核三角形角点对指数的贡献
6151 将非可和性归约到明确生成集上的正等周下界，排除仅在有限样本中观察到的扩张
6167 分别检查二维整系数上同调分解和不存在二维分类空间，不能从某个三维模型推出最小维数
6242 独立验证无挠与双曲性，并指定被所有有限商杀掉的非单位元
6258 将有限表现、无限性、单性及可和性拆成四个证明目标，防止它们来自不同极限对象
6333 消去候选正规生成元后证明商非平凡，单列在循环因子上指数和为正负一的困难情形
8813 核对同一初值迹、非负性和重整化解定义，再以可积分测试函数分离两个解
9360 用 m 为 1 和 2 检查超越次数定义，核实从有理线性无关到一般代数独立结论的桥接
9378 分开有限子族代数独立与多重 zeta 值线性基断言，按权重检查归约及系数域
""".strip().splitlines())
index=lines("CONTENTS.md")
papers={}
families={}
for i,line in enumerate(index):
    if m:=re.search(r"\*\*(\d{3})\. (.*?)\*\*",line):
        fid=m[1]
        families[fid]=[i+1,norm(m[2])]
    if m:=re.search(r"&emsp;.*\]\((preprints/.*?\.pdf)\)",line):
        end=next(j for j in range(i+1,len(index)) if "</td>" in index[j])
        abstract=norm(" ".join(index[i+1:end]))
        assert abstract
        papers[m[1]]=fid,i+1,abstract
ledger=list(csv.DictReader((here/"ledger.tsv").read_text(encoding="utf8").splitlines(),delimiter="\t"))
blobs=oid_map()
assert len(families)==379 and len(papers)==len(ledger)==748
rows=[["family","contents_line","pdf_git_blob","paper","signals","next_tests","review_route"]]
stats=Counter()
refs=Counter()
signals={}
for item in ledger:
    path=item["paper"]
    f,line,abstract=papers[path]
    assert f==item["family"]
    tests=[(tag,m[0],question) for tag,pattern,question in rules if (m:=re.search(pattern,abstract,re.I))]
    stats.update(tag for tag,_,_ in tests)
    signals.setdefault(f,set()).update(tag for tag,_,_ in tests)
    route={("0","0"):"正文提取",("0","1"):"核对范围页与清单",("1","0"):"核对版本及范围页",("1","1"):"核对正式题面"}[item["listed_source"],item["linked_in_scope"]]
    refs[f]+=1
    if not tests:
        tests=[("人工补题","目录行"+str(line),manual.pop(str(line)))]
    rows.append([f,line,blobs[path],path," / ".join(k+"="+s for k,s,_ in tests),
                 "；".join(q for _,_,q in tests[:3]) or "手工提取对象、前提和主结论",route])
assert not manual
write("abstracts.tsv",rows)
summary=[["family","contents_line","family_title","papers","signals","scope_lines_to_review","challenge_modules","configured_theorem_names"]]
cfg={}
for file in (root/"lean/ComparatorChallenges").rglob("*.json"):
    v=json.loads(file.read_text(encoding="utf8"))
    if "challenge_module" in v:
        cfg.setdefault(v["challenge_module"].replace(".","/")+".lean",set()).update(v["theorem_names"])
for f,(line,title) in families.items():
    scope=Path("lean/docs")/(f+".md")
    doc=lines(scope) if (root/scope).exists() else []
    candidates=[str(n+1) for n,t in enumerate(doc) if re.search(r"\b(?:only|rather than|assumes?|exclude\w*|outside|except|not|weaker|conditional|restricted)\b",t,re.I)]
    modules=sorted(set(re.findall(r"\(\.\./(ComparatorChallenges/[^#)]+\.lean)","\n".join(doc))))
    names=sorted(set().union(*(cfg[v] for v in modules)))
    summary.append([f,line,title,refs[f],",".join(sorted(signals[f])),",".join(candidates),",".join(modules),",".join(names)])
write("families.tsv",summary)
print("papers, signals, manual follow-ups",len(papers),stats,sum(r[4].startswith("人工补题") for r in rows[1:]))
print("families with scope cue lines", sum(bool(r[5]) for r in summary[1:]))
