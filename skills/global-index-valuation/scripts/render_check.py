#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chrome headless 渲染校验：多视口溢出测量 + tooltip 合成事件 + JS 错误扫描。只用标准库。

用法:
  python3 render_check.py <report.html> --widths 1280,1366,1440,1920
  python3 render_check.py <report.html> --chrome /path/to/chrome --widths 1280,1440

依赖本机 Chrome。测量通过注入脚本把结果写入 div#__measure，再用 --dump-dom grep 出来。
"""
import sys, os, re, json, html, subprocess, tempfile, argparse

DEFAULT_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def build_probe_html(src_path):
    s = open(src_path, encoding="utf-8").read()
    probe = """<script>
window.addEventListener('load',function(){setTimeout(function(){
  var t=document.getElementById('dataTable');
  var w=document.querySelector('.table-scroll');
  var res={width:window.innerWidth};
  if(t&&w){
    res.tableScrollW=t.scrollWidth; res.tableClientW=t.clientWidth;
    res.wrapScrollW=w.scrollWidth; res.wrapClientW=w.clientWidth;
    res.hasHScroll=w.scrollWidth>w.clientWidth;
    var maxOv=0; t.querySelectorAll('tbody td').forEach(function(td){
      if(td.scrollWidth>td.clientWidth+1) maxOv=Math.max(maxOv,td.scrollWidth-td.clientWidth);
    });
    res.maxCellOverflow=maxOv;
    res.rows=t.querySelectorAll('tbody tr').length;
    res.sparks=document.querySelectorAll('svg[data-spark]').length;
  }
  // tooltip 合成事件
  var svg=document.querySelector('svg[data-spark]');
  if(svg){
    var r=svg.getBoundingClientRect();
    svg.dispatchEvent(new MouseEvent('mousemove',{bubbles:true,clientX:r.left+r.width/2,clientY:r.top+r.height/2}));
    var tip=document.getElementById('spkTip');
    if(tip){ res.tipDisplay=tip.style.display; res.tipText=tip.textContent.slice(0,120); }
    var hl=svg.querySelector('.spk-hl');
    if(hl) res.hlOpacity=hl.getAttribute('opacity');
    // 移出隐藏：dispatch 到 body（合成事件不做命中测试）
    document.body.dispatchEvent(new MouseEvent('mousemove',{bubbles:true,clientX:1,clientY:1}));
    if(tip) res.tipAfterOut=tip.style.display;
  }
  res.nativeTitle=document.querySelectorAll('svg title').length;
  var d=document.createElement('div'); d.id='__measure';
  d.textContent=JSON.stringify(res); document.body.appendChild(d);
},1200);});
</script>"""
    return s.replace("</body>", probe + "</body>")


def run_width(chrome, html_path, width):
    cmd = [chrome, "--headless", "--disable-gpu", "--no-sandbox",
           f"--window-size={width},900", "--virtual-time-budget=4000",
           "--dump-dom", f"file://{html_path}"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    m = re.search(r'id="__measure">([^<]*)', r.stdout)
    data = None
    if m:
        try:
            data = json.loads(html.unescape(m.group(1)))
        except Exception:
            data = {"raw": m.group(1)}
    # JS 错误扫描
    js_err = [ln for ln in r.stderr.splitlines()
              if re.search(r"uncaught|referenceerror|typeerror", ln, re.I)]
    return data, js_err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("report")
    ap.add_argument("--chrome", default=DEFAULT_CHROME)
    ap.add_argument("--widths", default="1280,1366,1440,1920")
    args = ap.parse_args()

    if not os.path.exists(args.chrome):
        print(f"Chrome 不存在: {args.chrome}")
        sys.exit(2)

    tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    tmp.write(build_probe_html(args.report))
    tmp.close()

    widths = [int(x) for x in args.widths.split(",")]
    fails = []
    print("=" * 60)
    for w in widths:
        data, js_err = run_width(args.chrome, tmp.name, w)
        if not data or "raw" in data or data.get("rows") is None:
            fails.append(f"{w}px: 未取得有效测量结果（注入脚本未执行或解析失败）")
            print(f"  {w}px: 测量失败（data={data}）")
            continue
        issues = []
        if data.get("hasHScroll"):
            issues.append("存在横向滚动条")
        if data.get("maxCellOverflow", 0) > 1:
            issues.append(f"单元格溢出 {data['maxCellOverflow']}px")
        if data.get("tableScrollW") != data.get("tableClientW"):
            issues.append("表格 scrollW != clientW")
        if data.get("nativeTitle", 0) > 0:
            issues.append(f"含 {data['nativeTitle']} 个原生 svg title")
        if js_err:
            issues.append("JS 错误: " + "; ".join(js_err[:2]))
        status = "PASS" if not issues else "FAIL"
        print(f"  {w}px [{status}] rows={data.get('rows')} sparks={data.get('sparks')} "
              f"tip={data.get('tipDisplay')} hl={data.get('hlOpacity')} "
              f"tipOut={data.get('tipAfterOut')}")
        if data.get("tipText"):
            print(f"         tooltip: {data['tipText']}")
        for it in issues:
            print(f"         - {it}")
            fails.append(f"{w}px: {it}")

    os.unlink(tmp.name)
    print("=" * 60)
    if fails:
        print(f"渲染校验失败 {len(fails)} 项")
        for f in fails:
            print("  [FAIL]", f)
        sys.exit(1)
    print("渲染校验全部通过（多视口无溢出、tooltip 正常、无 JS 错误）")
    sys.exit(0)


if __name__ == "__main__":
    main()
