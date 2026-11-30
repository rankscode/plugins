# 一手事实检索

用一手资料核验公司、科技和 AI 领域的具体说法，例如财报数字、产品上线日期、模型指标和监管动作。

## 安装与使用

将本目录完整复制到 Codex 可发现的技能目录，例如 `~/.agents/skills/primary-source-research/`。保留 `references/` 的相对路径，然后在 Codex 中点名使用 `primary-source-research`。

> 用 primary-source-research 核实这款模型何时正式上线，以及官方公布的基准分数是否有独立复核。请附原文链接和日期。

技能将问题拆成可核验的命题，按事实类型查原始资料，主动寻找反证，分别标注来源层级与核验状态。输出先给结论，再列事实、证据和未核验项。

## 文件

- [技能入口](SKILL.md)
- [问题路由](references/question-router.md)
- [来源地图](references/source-map.md)
- [交叉核验](references/verification.md)
- [简报模板](references/output-template.md)
- [长期跟踪台账](references/ledger.md)
