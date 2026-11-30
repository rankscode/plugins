#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""交互式数据总表静态自检。只用标准库。

用法: python3 table_validate.py <report.html>
退出码: 0 全部通过; 1 存在失败项。
"""
import sys, re, html

FAIL = []
PASS = []


def check(cond, ok_msg, fail_msg):
    if cond:
        PASS.append(ok_msg)
    else:
        FAIL.append(fail_msg)


def main(path):
    try:
        s = open(path, encoding="utf-8").read()
    except Exception as e:
        print(f"无法读取文件: {e}")
        sys.exit(1)

    # --- 占位残留 ---
    for tok in ("undefined", "NaN", "[object Object]", "/*__PAYLOAD__*/"):
        # undefined 允许出现在防御性判断 v===undefined 中，这里只报出现次数供人工复核
        n = s.count(tok)
        if tok == "undefined":
            check(True, f"undefined 出现 {n} 次（需人工确认均为防御判断）", "")
        else:
            check(n == 0, f"无 {tok} 残留", f"发现 {n} 处 {tok} 残留")

    # --- 原生 title（趋势图禁用）---
    title_tags = len(re.findall(r"<title\b", s, re.I))
    check(title_tags <= 1, f"title 标签 {title_tags} 个（允许 1 个为 HTML head 标题）",
          f"发现 {title_tags} 个 title 标签，趋势图禁止原生 title")

    # --- tooltip 挂载 ---
    check("document.body.appendChild" in s and ("spkTip" in s or "tipDiv" in s),
          "tooltip div 已挂载到 document.body",
          "未找到 document.body.appendChild(tooltip)，tooltip 不会显示")

    # --- 浮动表头 ---
    check("position:fixed" in s.replace(" ", "") or "position: fixed" in s,
          "存在 position:fixed 浮动表头样式", "未找到 position:fixed，浮动表头可能缺失")
    check("float-head" in s or "floatWrap" in s,
          "存在浮动表头克隆逻辑", "未找到浮动表头克隆逻辑")
    check("offsetWidth" in s, "浮动表头有逐列宽度同步", "未找到 offsetWidth 逐列同步")

    # --- 排序用副本 ---
    check(re.search(r"\[\s*\.\.\.\s*\w+\s*\]\s*\.sort", s) is not None,
          "排序作用于数组副本 [...]", "未找到 [...arr].sort，可能原地排序污染数据")

    # --- 自适应布局 ---
    check("overflow-x:visible" in s.replace(" ", "") or "overflow-x: visible" in s,
          "表格容器 overflow-x:visible（无横向滚动条）", "未找到 overflow-x:visible")

    # --- 数据数组结构 ---
    m = re.search(r"TREND_MONTHS\s*=\s*\[([^\]]*)\]", s)
    n_months = len(re.findall(r'"', m.group(1))) // 2 if m else 0
    check(n_months >= 1, f"月份数组 {n_months} 个月", "未找到 TREND_MONTHS 数组")

    # 每条趋势数组长度 == 月份数
    trends = re.findall(r'"([^"]+)"\s*:\s*\{\s*s\s*:\s*"[^"]*"\s*,\s*v\s*:\s*\[([^\]]*)\]', s)
    bad = []
    for name, vals in trends:
        cnt = len([x for x in vals.split(",") if x.strip()])
        if cnt != n_months:
            bad.append(f"{name}:{cnt}")
    check(len(bad) == 0,
          f"{len(trends)} 条趋势数组长度均为 {n_months}",
          f"趋势数组长度不符: {', '.join(bad)}")

    # --- tooltip 数值两位小数 ---
    check("toFixed(2)" in s, "tooltip 数值用 toFixed(2)", "未找到 toFixed(2)，小数位可能不统一")

    # --- 数据源标注 ---
    check("data-src" in s, "趋势图带 data-src 来源标注", "未找到 data-src，tooltip 无来源")

    print("=" * 50)
    print(f"静态自检: {len(PASS)} 通过, {len(FAIL)} 失败")
    print("=" * 50)
    for f in FAIL:
        print("  [FAIL]", f)
    if not FAIL:
        print("  静态检查全部通过")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 table_validate.py <report.html>")
        sys.exit(2)
    main(sys.argv[1])
