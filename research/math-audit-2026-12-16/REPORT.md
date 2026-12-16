# 数学语料的证据分层与有效界的可计算性

2026-12-16 · [mathpy 审计基线 0a7d702ba7](https://github.com/makai891124-prog/mathpy/tree/0a7d702ba75db81ba09de7600adeefcd637588c1) · [复核程序](check.py) · [跨项目总报告](https://github.com/makai891124-prog/manhua-agi-roadmap-and-audits/blob/main/research/math-audit-2026-12-16/INDEX.md)

**结论**　这个镜像适合高价值的“稿件—精确陈述—证明对象”对齐研究。最迫切的任务是绑定版本并修复索引。稿件、结果族、Comparator 配置、Lean 声明的粒度不同。以下统计与推导独立完成。原稿与已有形式化归原作者所有，详见仓库 README 和许可。

## 全目录复核

`ledger.tsv` 按 `CONTENTS.md` 的 748 条 PDF 路径逐稿列出 379 个结果族，全部可在 Git 树中找到。两列布尔值分别指 `lean/formalization.yaml` 的 sources 路径和所属族 `lean/docs/NNN.md` 的稿件链接。后两列计数为该族文档链接到的 challenge 模块对应的 YAML 声明数和 JSON theorem_names 数，族内去重，同族各稿共享，**不能按行相加或归为单稿证明**。末列按标题及关联状态生成优先复核问题。全量工作为索引与文件核查，正文深审聚焦下列四族。

|现版稿件归类|两者都列|仅 YAML|仅范围页|均未列|
|---|---:|---:|---:|---:|
|行数|196|1|174|377|

- YAML 的 199 个 sources 有 197 个命中现版目录，涉及 144 族。`Taming-implies-compatibility-on-four-manifolds` 指向 9 月 23 日版，目录使用 10 月 6 日版。`VP-and-VNP-are-different-November-23-2026/paper.pdf` 也未精确匹配。请按内容哈希核对更名、换版与依赖。
- 252 个族有范围页。其 453 个不同 challenge 路径全部可接到 JSON。共 456 个配置，按 challenge 汇总 629 个声明名。YAML 只登记 291 条配置与声明配对，涉及 229 个 challenge 模块。逐条检查目标路径、证明文件路径和 JSON 名称均匹配。清单末尾仍为 `review.status = unchecked`。
- 第二评审质疑用 README 的约 42% 代表每族验证。接受。以上三个分母都不足以定义论文主结论的覆盖率。厂商与镜像的代码版本也需要分别记录。本次没有在 Lean 4.34.1 上重建整个库或运行 Comparator。挑战文件中保留的 `sorry` 是题面占位，不能直接据此评判解答。后续可参照 [Bajpai 与 Rheinbach 的 QED_LEAF 预印本](https://arxiv.org/abs/2612.17783)，在候选代码运行之前固定题面、工具链与允许的公理，隔离重放后比较。

## 四族逐项裁决

|族|目录稿数 / 范围页稿数 / 配置声明名|数学审查及下一步|
|---|---|---|
|032|5 / 1 / 1|`lean/docs/032.md` 只指向复乘阿贝尔簇的有理 Hodge 类主陈述，明确排除 Tate 与 Hodge 标准猜想两项推论。`history.md` 10 月 7 日条目另有三篇撤稿。Weil 八维簇原消去步骤按撤稿说明给出 $-m-m=-2m$，不满足零代数交数条件。应追踪两篇依赖稿的失效路径，逐版核对现证明有没有调用原构造。不能据此撤销另一篇稿件。|
|382|8 / 8 / 38|`lean/docs/382.md` 明列未覆盖一般张量界、滤过比较、周期单值化、Mumford–Tate 等。`Schanuel.lean` 的结论若成立，取 $1,i\pi$ 在有理数上线性无关，指数为 $e,-1$，添加代数数 $i$ 不改变超越次数，于是 $e,\pi$ 代数独立。这个推论可复核，核心前提需另验。优先把 p 进版本的指数收敛域与复数版本分开。|
|383|3 / 3 / 20|`lean/docs/383.md` 把一般型簇例外集外有限性和只依赖亏格、数域的一致界分开。固定参数的有限并不推出一致有界。下文核算 `EffectiveABC.lean` 中最优常数问题。|
|384|1 / 1 / 5|`lean/ComparatorChallenges/ExtendedRiemannHypothesis.lean` 第 98–111 行对所有满足延拓性质的函数作蕴含断言。延拓存在需另接证明，唯一性可用去掉 1 的连通域上恒等定理。`HeckeArtin.lean` 的对象和零极点结论也要分别验收。这里没有发现反例，也没有独立证实 ERH。|

目录外还有 31 个 preprints 子目录，其中 3 个 README 为撤稿公告。其余目录未计作新论文。族号的最大值与族数不同。

## 独立研究札记 · 从有效性到可检验的整数证书

`lean/ComparatorChallenges/EffectiveABC.lean` 第 18–43、73–81 行给出超大截断和极值题面。若 $\delta=p/q>0$ 为既约分数，对本原正整数三元组 $a+b=c$，优化比值等价于比较

$$B(a,b)=c^q/\big(\operatorname{rad}(a)\operatorname{rad}(b)\operatorname{rad}(c)\big)^{p+q}.$$

三数两两互素保证分解，正数取 $q$ 次幂保序。可用整型交叉乘法判定并列，避免对数舍入。对 $\delta=1/2$ 且 $a\le b,c\le1024$，筛法和有理运算穷举 159482 组，唯一极大点 $(3,125,128)$ 给出 $2048/3375$。这是全域最优比值平方的**下界**。设 $\eta=\delta/(1+2\delta)$，在此例中 $\eta=1/4$，题面的第一层参数已达 $2^{256000}$，其后还套有三层指数。即使取得该有效界，逐个枚举到截断仍不可行。

可以先开发有拒绝证据的分块搜索。若一块候选有 $c\le U$ 且可证明根基至少为 $L$，当前纪录为 $N/D$，当 $D U^q<N L^{p+q}$ 时整块严格淘汰。等号保留以免漏掉并列点。可从已知整除约束导出 $L$，先在 1024 范围内核对所有淘汰块、极值和并列集合，再增加上限并报告淘汰率。若无法证明全域覆盖，只发表已检验范围内的纪录。

## 复现

在任意目录运行 `python check.py` 做精确枚举。在被审提交的干净 Git 检出中运行 `python <报告目录>/check.py --repo . --output ledger-new.tsv`，与随附台账逐字节比较。扫描器按当前 Markdown 与 YAML 的固定排版读取，解析断言不通过需先审查格式变化。
