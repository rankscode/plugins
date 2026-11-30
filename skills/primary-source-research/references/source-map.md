# 来源地图

## 判断一个站点值不值得用（6 问）

1. 它是否给出**一手文件链接**，而不是只复述？
2. 是否有**署名作者**和可联系的编辑？
3. 是否有**更正/撤稿政策**？
4. 数字是否标明**口径**（时间范围、币种、GAAP 与否）？
5. 是否区分**事实段落与评论段落**？
6. 它的信息是否大量转引其他媒体（互引循环 = 看起来多家报道，实则一条通稿）？

任一为"否"，最多当 L3 线索，不能当证据。

## 领域入口表

以下为常用一级入口。**"官方"优先于"权威媒体"，"原文"优先于"摘要"。** 域名会变，以当事人官网实际链接为准。

### 公司

| 需要 | 入口 |
|---|---|
| A 股公告原文 | `cninfo.com.cn`（巨潮资讯）、上交所 / 深交所 / 北交所官网 |
| 港股公告原文 | `hkexnews.hk` |
| 美股披露 | `sec.gov/edgar`（10-K/10-Q/8-K/20-F/6-K）、全文检索 `efts.sec.gov` |
| 中国未上市企业 | `gsxt.gov.cn`（国家企业信用信息公示系统） |
| 英国公司 | Companies House（`find-and-update.company-information.service.gov.uk`） |
| 日本公司 | 法人番号公表サイト、`EDINET` |
| 美国私募融资 | SEC Form D |
| 诉讼文书 | `courtlistener.com`、PACER |
| 官方表态 | 公司 IR 页、官方 newsroom |

**注意**：`sec.gov` 会对无 User-Agent 的请求返回 403。用带联系方式的 UA，或改用 `efts.sec.gov/LATEST/search-index` 接口与 `data.sec.gov` 的 JSON 接口。

#### 口头表述（电话会、采访、发布会问答）

管理层口头表态是财经新闻最主要的失真来源，因为**它通常没有官方逐字稿**。

- 电话会原话一般只有媒体速记 → 标 `L3·待官方录音核实`，不能当 L1。
- 多家媒体措辞高度一致，往往同源于一份速记或通稿，**不构成独立验证**。数来源时要数"独立采集"，不是数转载。
- 书面稿与口头表述冲突时：以书面稿为口径基准，但两样都记录——市场交易的常常是口头指引。
- 口头表述里的"投入""资本支出""支出""费用"是四个不同口径，转述时最容易被合并成一个"投入"。回到原话逐字比对。
- 电话会回放/录音通常在 IR 页面的"业绩电话会"栏目，需要注册；拿不到就明写"仅有媒体转述"。

### 科技

| 需要 | 入口 |
|---|---|
| 国际标准正文 | IETF `datatracker.ietf.org`（RFC/draft）、W3C `w3.org/TR`、`3gpp.org`、IEEE、ISO |
| 硬件接口标准 | USB-IF、PCI-SIG、JEDEC、Khronos |
| 专利 | Google Patents、USPTO Patent Public Search、EPO Espacenet、WIPO PATENTSCOPE、CNIPA |
| 产品真实行为 | 官方 docs、changelog、release notes、status page |
| 漏洞与安全 | CVE/NVD、厂商安全公告、CISA KEV 目录 |
| 代码与实现 | GitHub releases / tags / commit（`api.github.com` 取 JSON 比网页更稳） |

**专利的正确用法**：专利证明"申请过"，不证明"已实现"或"已商用"。专利里的性能数字是实施例，不是产品实测。要看专利与产品的关联，需要找产品文档里的对应特征。

### AI

| 需要 | 入口 |
|---|---|
| 模型能力与限制 | 各家 model card / system card（`openai.com`、`anthropic.com`、`deepmind.google/models`、`ai.meta.com`） |
| API 变更、弃用 | 官方 changelog / release notes |
| 论文（未评审） | `arxiv.org` |
| 论文（含评审意见） | `openreview.net`（可看评分与作者回应）、ACL Anthology、NeurIPS/ICML/ICLR proceedings |
| 独立评测 | HELM（`crfm.stanford.edu/helm`）、SWE-bench（`swebench.com`）、ARC Prize（`arcprize.org`）、METR（`metr.org`）、LMArena（人类偏好榜） |
| 算力与趋势 | Epoch AI（`epoch.ai`）、芯片厂商 datasheet、厂商财报 |
| 监管原文 | 欧盟 AI Act（`eur-lex.europa.eu`）、`cac.gov.cn`、NIST AI RMF |
| 事故与滥用 | AI Incident Database（`incidentdatabase.ai`，策展型，属 L2/L3） |

**评测站的读法**：先看"谁提交、谁出钱、测什么、怎么算分"。人类偏好榜（如 LMArena）反映的是"用户投票偏好"，不是能力上限；自选提交的榜单存在幸存者偏差——表现差的不提交。

## 本机可达性（2026-11 实测，会变）

| 目标 | 状况 | 绕行 |
|---|---|---|
| `github.com` 网页 | 直连超时 | 用 `api.github.com` 取 releases/tags/commits |
| `patents.google.com` | 直连超时 | 用 USPTO / Espacenet / CNIPA |
| `lmarena.ai` | 直连超时 | 用论文或 HELM 等替代评测 |
| `platform.openai.com` | 直连超时 | 用 `openai.com/index` 与官方文档镜像 |
| `sec.gov` | 无 UA 返回 403 | 带 UA，或走 `data.sec.gov` / `efts.sec.gov` |
| `gsxt.gov.cn` | 常返回 521（反爬） | 需浏览器交互，或改用交易所公告中的工商信息 |
| `cninfo.com.cn`、`hkexnews.hk`、`arxiv.org`、`metr.org`、`arcprize.org`、`swebench.com` | 可用 | — |
| 交易所公告 PDF（如 `media-*.todayir.com`） | 抓取工具不支持 `application/pdf` | 改用公司官方新闻稿页，或交易所的 HTML 版本；PDF 未解析必须在输出里注明 |

**规则**：抓不到 ≠ 不存在。抓取失败时必须在输出里写"未直接核验（网络不可达）"，而不是默认事实为假。

## 检索语法（按有效性排序）

```
"精确短语"                        # 先锁定原文里最可能出现的字符串
site:sec.gov "revenue" 10-K       # 域名限定，直达披露
filetype:pdf 年报                  # 找原始文件而非网页摘要
after:2026-01-01 before:2026-12-01 # 时间限定，防旧闻
"引号词组" -site:zhihu.com         # 排除聚合与问答站
```

检索工具若不支持上述算子，改用**名词组合**：`主体全称 + 文件类型词`（如 `10-K`、`model card`、`system card`、`changelog`、`公告`、`招股书`）+ 年份。文件类型词比形容词有效得多——搜"最新进展"得到观点，搜"system card"得到原文。

## 一手源的三种"看起来像但不是"

1. **公司博客讲自己**：L1，可用，但要与 L0 交叉（尤其财务与用户数）。
2. **行业报告（含付费）**：多为估算模型，属 L3；引用时必须写"该机构估算"。
3. **新闻稿转载站**：同一份通稿的多次复制，看似多源，实为一源。
