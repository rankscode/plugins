# 全球股指估值 Skill

用于从指数编制机构及 GuruFocus 等公开来源更新估值数据，生成可离线查看的交互式 HTML 报告。

- [技能入口](skills/global-index-valuation/SKILL.md)
- [详细报告规范](skills/global-index-valuation/references/detailed_report.md)
- [指数范围与口径](skills/global-index-valuation/references/index_scope.md)
- [HTML 模板](skills/global-index-valuation/assets/table_template.html)

将 `skills/global-index-valuation` 整个目录放入 Codex 可发现的技能目录。可用以下提示运行。

> 用 global-index-valuation 拉取各市场最新的原指数估值。采用详细报告模式，优先用指数编制机构官方数据，并用 GuruFocus 等独立来源核验可比字段。标明观测日期及口径，输出单文件交互式 HTML。

调整范围、报告结构或核验方法后，把相应的技能文件修改提交到 Git。季度或月度报告使用各自的数据日期，历史报告可以单独归档。

## 报告示例

[2026-11-30 全球股指估值详细报告](reports/2026-11-30-global-index-valuation.html)。下载 HTML 后用浏览器打开，可离线使用。

## 一手事实检索 Skill

用于核验公司、科技和 AI 领域的事实，区分来源层级与核验状态，并附上原文链接及日期。

- [安装与使用示例](skills/primary-source-research/README.md)
- [技能入口](skills/primary-source-research/SKILL.md)
