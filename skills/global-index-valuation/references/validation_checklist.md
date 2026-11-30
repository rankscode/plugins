# 交付前四层校验清单

> 不靠肉眼，靠脚本。每一层不过，不得进入下一层。

## 第 1 层：静态自检（`scripts/table_validate.py`）

- [ ] HTML 标签平衡（table/thead/tbody/tr/td 配对）。
- [ ] 数据数组存在且结构正确：每条记录字段齐全，趋势数组长度 = 月份数组长度（如 13）。
- [ ] 趋势序列中的 `null` 只出现在确实无数据的月份，不出现 `NaN`/`Infinity`。
- [ ] 无占位残留：`undefined`、`NaN`、`[object Object]`、`/*__XXX__*/`。
- [ ] 趋势 SVG 无原生 `<title>` 元素。
- [ ] tooltip 挂载检查：源码中存在 `document.body.appendChild` 且对象是 tooltip div。
- [ ] 排序用副本：源码中排序语句作用于 `[...arr]` 而非原数组。
- [ ] 浮动表头存在：源码含 `position:fixed` 的克隆表头逻辑、点击转发、逐列宽度同步。
- [ ] 数字小数位统一、分位窗口为四位数起始年。

## 第 2 层：语法（`node --check`）

抽取 `<script>` 内联 JS 存临时文件，跑 `node --check`。注意：若 JS 里有 DOM 相关顶层代码，`node --check` 只检查语法不执行，安全。

## 第 3 层：运行时（DOM 桩 / 逻辑核对）

- [ ] 用 Node DOM 桩执行内联 JS，确认渲染行数 = 数据条数（含分组行则 = 数据条数 + 分组数）。
- [ ] 排序逻辑：模拟点击，验证升序/降序/N/A 居末；验证排序后走平铺视图、恢复按钮回分组。
- [ ] 趋势末点与主表值一致（同源时）。
- [ ] 每个 tooltip 热区有 `data-nm`/`data-m`/`data-v`/`data-src`/`data-line`。
- [ ] 数据性质校验：如分位值做单调性检验，确认字段是真分位。

## 第 4 层：渲染（Chrome headless，`scripts/render_check.py`）

### 4.1 多视口溢出测量
在 1280 / 1366 / 1440 / 1920 四种宽度下注入测量脚本，检查：
- `table.scrollWidth === table.clientWidth`
- `wrap.scrollWidth === wrap.clientWidth`
- 每个 `td.scrollWidth <= td.clientWidth + 1`
- 无横向滚动：`hasHScroll === false`

### 4.2 合成事件测 tooltip
- 对某趋势图 dispatch `mousemove`，检查 tooltip `display==="block"` 且内容含指数名/月份/两位小数/来源。
- 检查当前点高亮环 `opacity` 从 0 变为非 0。
- **移出隐藏必须 dispatch 到 `body`**（合成事件不做命中测试，target 恒为 dispatch 元素）。
- 检查无原生 `<title>`。

### 4.3 JS 错误扫描
`grep -i -E "uncaught|referenceerror|typeerror"` headless stderr。macOS 显示相关警告（如 GPU/color profile）不是 JS 错误，可忽略。

## headless 高频陷阱（已踩过）

1. **`/tmp` 在 Bash 调用间不持久**：校验脚本与运行必须在同一次 Bash 调用里完成（写脚本 + 执行 + 读取结果串在一起），否则下一次调用找不到文件。
2. **tooltip 挂载**：`spkTip` 必须 `document.body.appendChild`，否则 DOM 里根本没有，--dump-dom 也查不到。
3. **合成事件 target**：dispatchEvent 不命中测试，测"移出隐藏"dispatch 到 body 而非 svg。
4. **"均值居中"下点分布不对称**是正确行为，不要把校验写成上下等距断言。
5. **`--dump-dom` 拿不到 JS 动态结果**：需要注入测量脚本把结果写进 DOM（如新增一个 `div#__measure`），再 grep 出来。
6. **无动画截图**：如需截图验证，用 `--virtual-time-budget` 并禁用图表入场动画，避免截到半帧。

## 校验通过的判据

四层全过 + 浏览器实测 26 行表格、趋势图数量正确、tooltip 显示正确、四种视口无溢出、无 JS 错误。任何一层失败，修复后从该层重跑。
