# 交互规格：6 类组件的完整实现与返工根治

> 本文档每一条"返工根因"都来自真实的多轮用户反馈。按本文档实现可跳过那些返工轮次。
> 交互与配色解耦：下列所有行为不依赖具体色值，换主题色不影响功能。

---

## 1. 列头排序（Click-to-Sort）

### 目标行为
- 点击任意带 `data-key` 的表头：首次升序、再次降序、第三次再升序。
- 表头显示排序指示：未排序 `↕`、升序 `▲`、降序 `▼`；当前排序列高亮指示符。
- `N/A`（`null` / `undefined`）恒排末尾，不参与升降序。
- 字符串列用 `localeCompare(...,"zh")` 按中文排序；数值列按数值排序。
- 排序用副本 `const list=[...arr].sort(...)`，**绝不原地排序原数组**。

### 代码骨架
```js
let curSort=null, curDir=1;
document.querySelectorAll("#dataTable thead th[data-key]").forEach(th=>{
  th.classList.add("sortable");
  th.insertAdjacentHTML("beforeend",'<span class="sort-ind">↕</span>');
  th.addEventListener("click",()=>{
    const k=th.dataset.key;
    curDir = (curSort===k) ? -curDir : 1;   // 同列反转，异列重置升序
    curSort=k;
    document.querySelectorAll("#dataTable thead th").forEach(t=>{
      t.classList.remove("sort-asc","sort-desc");
      const i=t.querySelector(".sort-ind"); if(i) i.textContent="↕";
    });
    th.classList.add(curDir>0?"sort-asc":"sort-desc");
    th.querySelector(".sort-ind").textContent = curDir>0?"▲":"▼";
    const list=[...indices].sort((a,b)=>{
      const va=a[k], vb=b[k];
      const an=(va===null||va===undefined), bn=(vb===null||vb===undefined);
      if(an&&bn) return 0;
      if(an) return 1;            // N/A 恒末尾
      if(bn) return -1;
      if(typeof va==="string") return String(va).localeCompare(String(vb),"zh")*curDir;
      return (va-vb)*curDir;
    });
    renderRows(list);
  });
});
```

### 返工根因
- **污染原数据**：直接 `indices.sort(...)` 会改变原数组顺序，导致下方图表标签顺序错乱。必须用副本。
- **N/A 跳到最前**：若不特判 `null`，升序时 `null` 会被当作 0 排到开头。必须先判空、恒返回末尾。
- **中文列乱序**：默认 `localeCompare()` 对中文排序不符合预期，必须传 `"zh"` 参数。

---

## 2. 页面级浮动表头（Floating Header）

### 目标行为
- 页面向下滚动、经过长表时，表头脱离原位、钉在视口顶部（`position:fixed`）。
- 表头滚出表格底部区域后自动消失。
- 浮动表头每列宽度与原表头逐列对齐；横向滚动时同步 `scrollLeft`。
- 点击浮动表头同样能触发排序。

### ⚠️ 关键决策：不要用 `position:sticky`
用户明确要"页面滚动时浮动"，不是"容器内吸顶"。`sticky` 有三大坑：
1. 外层容器只要有任何 `overflow`（`overflow-x:auto`、`overflow:hidden`），`sticky` 就受限于该容器而非视口，页面滚动时不生效。
2. `border-collapse:collapse` 在 Safari 下 sticky 表头有渲染 bug。
3. 表格若设 `overflow:hidden` 做圆角，同样破坏 sticky。

**根治办法：JS 克隆 thead 到 fixed 顶栏。** 表格用 `border-collapse:separate`（圆角移到首末 th 的伪元素或 `thead th:first-child`），容器只保留必要的 overflow。

### 代码骨架
```js
(function(){
  const wrap=document.querySelector(".table-scroll");
  const table=document.getElementById("dataTable");
  const thead=table&&table.querySelector("thead");
  if(!wrap||!thead||typeof wrap.getBoundingClientRect!=="function") return;
  const origTh=Array.from(thead.querySelectorAll("th"));
  const floatWrap=document.createElement("div");
  floatWrap.className="float-head";       // CSS: position:fixed;top:0;left:0;right:0;display:none;z-index:99
  const floatTable=document.createElement("table");
  floatTable.innerHTML=thead.innerHTML;
  floatWrap.appendChild(floatTable);
  document.body.appendChild(floatWrap);
  const floatTh=Array.from(floatTable.querySelectorAll("th"));
  // 点击转发到原表头（排序联动）
  floatTh.forEach((fth,i)=>{
    fth.style.cursor="pointer";
    fth.addEventListener("click",()=>{ if(origTh[i]) origTh[i].click(); });
  });
  function sync(){
    const rect=wrap.getBoundingClientRect();
    const headerH=thead.offsetHeight||40;
    // 表头已滚出视口顶部 且 表格底部还没离开 → 激活
    const active = rect.top<=-headerH && rect.bottom>headerH+60;
    if(active){
      floatWrap.style.display="block";
      floatWrap.style.left=Math.max(0,rect.left)+"px";
      floatWrap.style.width=rect.width+"px";
      floatTable.style.width=table.offsetWidth+"px";
      floatTh.forEach((fth,i)=>{ if(origTh[i]) fth.style.width=origTh[i].offsetWidth+"px"; });
      floatWrap.scrollLeft=wrap.scrollLeft;
    }else{
      floatWrap.style.display="none";
    }
  }
  window.addEventListener("scroll",sync,{passive:true});
  window.addEventListener("resize",sync);
  wrap.addEventListener("scroll",sync,{passive:true});
  sync();
})();
```

### 返工根因
- **"表头没固定"反馈**：多半是用了 `sticky` 且父容器有 `overflow`，或用户要的是页面级而非容器级。先确认需求，再选方案——默认按页面级 fixed 实现。
- **浮动表头列错位**：必须逐列同步 `offsetWidth`，不能只设整体宽度。
- **浮动表头点不动**：克隆表头没有原表头的事件监听器，必须显式转发点击。

---

## 3. 市场/类别分组表头

### 目标行为
- 默认视图按业务维度分组（如：①人民币中国市场 ②美元美国 ③欧洲 ④亚太发达 ⑤其他新兴）。
- 每组一行深色分组表头，跨所有列（`colspan=列数`），含分组名 + 成员数 + 利率锚等备注。
- 组内行按 `market-xx` class 着色（颜色可换）。
- 点击任意列头排序 → 自动切换为平铺视图（去掉分组行），便于纵向比较。
- "↺ 恢复分组视图"按钮 → 重置排序状态并回到默认分组。

### 代码骨架
```js
const groups=[
  {label:"① 人民币 · 中国市场", ms:["cn","hk"], sub:"共10个指数 | 利率锚：中债10Y 1.58%"},
  {label:"② 美元 · 美国市场",   ms:["us"],     sub:"共2个指数 | ERP为负，定投暂停"},
  // ...
];
function renderGrouped(){
  tb.innerHTML="";
  groups.forEach(g=>{
    const gr=document.createElement("tr"); gr.className="group-row";
    gr.innerHTML='<td colspan="'+COLS+'">'+g.label+'<span class="grp-sub">'+g.sub+'</span></td>';
    tb.appendChild(gr);
    indices.filter(d=>g.ms.includes(d.m)).forEach(d=>{
      const r=document.createElement("tr"); r.className="market-"+d.m;
      r.innerHTML=rowHTML(d); tb.appendChild(r);
    });
  });
}
renderGrouped();  // 默认分组
// 排序按钮的 click 里调用 renderRows(list) → 平铺
// 恢复按钮：
resetBtn.addEventListener("click",()=>{
  curSort=null; curDir=1;
  clearSortIndicators();
  renderGrouped();
});
```

### 返工根因
- **排序后分组行残留**：排序走的是 `renderRows(list)`（平铺），不要在平铺里再插入分组行。
- **恢复按钮无效**：必须同时重置 `curSort`/`curDir` 和表头指示符，否则再次点击排序沿用旧列旧方向。

---

## 4. 行内趋势迷你图（SVG Sparkline）

### 目标行为
- 每行一个行内 SVG，宽约 90–124px、高约 38–40px，随表格列宽调整。
- 时间窗口固定（如 13 个月），每月一个点。
- 每个可得月份画同大小实心圆（统一 `r=2.6`、`opacity=.85`），连续可得月份用实线连接。
- `null` 月份不画点、不连线（断段显示），**不补值、不插值、不平移**。
- 标尺：以可得月份的**均值**为中部灰色虚线基准（`yAvg`），上下按 `max|v-avg|×1.15` 对称延伸；`half=0` 时兜底为 1。
- 内置同色圆环 `.spk-hl`（`r=5`）高亮当前吸附点，切图自动熄灭上一个。
- SVG 上带 `data-spark`/`data-nm`/`data-src`/`data-line` 属性供 tooltip 使用。
- 绝对禁止原生 `<title>`。

### 代码骨架
```js
const W=92,H=38,P=4;
const x=i=>P+(i/(MONTHS.length-1))*(W-2*P);
const vals=t.v.map((v,i)=>({i, v:(typeof v==="number"?v:null), m:MONTHS[i]})).filter(p=>p.v!==null);
if(vals.length===0) return '<span class="na">N/A</span>';
const avg=vals.reduce((s,p)=>s+p.v,0)/vals.length;
let half=Math.max(...vals.map(p=>Math.abs(p.v-avg)))*1.15;
if(!(half>0)) half=1;
const y=v=>H/2-((v-avg)/half)*(H/2-P);
const line=vals.map(p=>({i:p.i,x:x(p.i),y:y(p.v),v:p.v,m:p.m}));
// 断段：仅相邻月份连成一段
const segs=[];
line.forEach(p=>{const last=segs[segs.length-1];
  if(last&&p.i===last[last.length-1].i+1) last.push(p); else segs.push([p]);});
const polys=segs.map(s=>s.length>1
  ?'<polyline points="'+s.map(p=>p.x.toFixed(1)+','+p.y.toFixed(1)).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="1.6" opacity=".85"/>':'')
  .join('');
const visDots=line.map(p=>'<circle cx="'+p.x.toFixed(1)+'" cy="'+p.y.toFixed(1)+'" r="2.6" fill="'+c+'" opacity=".85"/>').join('');
const hitDots=line.map(p=>'<circle cx="'+p.x.toFixed(1)+'" cy="'+p.y.toFixed(1)+'" r="7" fill="transparent" pointer-events="all"/>').join('');
const lineAttr=line.map(p=>p.m+":"+p.v+":"+p.x.toFixed(1)+":"+p.y.toFixed(1)).join(",");
return '<svg width="'+W+'" height="'+H+'" viewBox="0 0 '+W+' '+H+'" data-spark="1" data-nm="'+d.name+'" data-src="'+t.s+'" data-line="'+lineAttr+'" style="display:block;margin:auto;overflow:visible;cursor:crosshair">'
  +'<line x1="'+P+'" y1="'+y(avg).toFixed(1)+'" x2="'+(W-P)+'" y2="'+y(avg).toFixed(1)+'" stroke="#999" stroke-width="1" stroke-dasharray="2,2" opacity=".55"/>'
  +polys+visDots
  +'<circle class="spk-hl" cx="0" cy="0" r="5" fill="none" stroke="'+c+'" stroke-width="2" opacity="0"/>'
  +hitDots+'</svg>';
```

### 返工根因（这是返工最密集的组件）
1. **小数位不统一**：插值/计算时产生 `13.379999` 尾差。所有绘制坐标用 `toFixed(1)`、所有显示值用 `toFixed(2)`。
2. **点粗细/大小不一**：曾按"实测/插值/平延"用不同点型。用户要求全部统一实心点——数据性质只靠 tooltip 标注，不靠点外观。
3. **标尺 min-max 拉满**：放大微小波动观感。改用均值居中 + `×1.15` 对称延伸。注意"均值居中下点分布天然不对称"是正确行为，不要写成上下等距断言。
4. **当前点无高亮**：加 `.spk-hl` 圆环，tooltip 显示时移到吸附点、切图熄灭旧环。
5. **不要插值/平移**：用户明确要真实数据后，删除全部锚点/插值/平延机制，`null` 直接断线。
6. **数据单调性校验**：分位等字段要验证是真实序列——取若干已知月份，确认该指标值与其分位严格同向（指标越高分位越高），证明字段是真分位而非字段名误读；分位窗口起止年也要与指数发布年份自洽（如某指数某年才发布，就不可能有更早的起始分位）。具体数值由执行时用本平台数据现取现验。

---

## 5. 逐点 Tooltip（自绘 + 最近点吸附）

### 目标行为
- 鼠标移入任一趋势图区域即触发，按像素距离吸附最近月份点。
- 显示：指数名 · 月份 · PE 值（两位小数）· 数据来源与口径。
- 自绘 HTML `div`，`position:fixed`，跟随鼠标并带边缘翻转（贴近视口右/下边缘时翻到反侧）。
- 当前吸附点以同色圆环高亮。
- 滚动或移出图区自动隐藏。
- 触摸端 `pointerdown` 可点按。
- **禁止系统原生 `<title>`**。

### ⚠️ 三大返工根因（务必逐条避开）
1. **tooltip 不显示**：最常见是创建 `div` 后**漏了 `document.body.appendChild(tipDiv)`**——元素从未挂载 DOM，悬停必然无反应。必须挂载。
2. **逐圆 hit-testing 不稳**：`fill="transparent"` 的圆在部分环境不可靠（默认 `visiblePainted`）。改为**整 SVG 监听 + 最近点吸附**，热区圆加 `pointer-events="all"` 作为辅助。
3. **原生 title 延迟**：用户明确不要系统默认提示，删除 SVG 根和每个热区的 `<title>`，全部走自绘 HTML。

### 代码骨架
```js
(function(){
  if(typeof document==="undefined") return;
  const tipDiv=document.createElement("div");
  tipDiv.id="spkTip";
  tipDiv.style.cssText="position:fixed;display:none;z-index:99999;pointer-events:none;background:rgba(33,33,33,.94);color:#fff;font-size:12px;line-height:1.6;padding:6px 10px;border-radius:6px;box-shadow:0 2px 10px rgba(0,0,0,.35);white-space:nowrap";
  document.body.appendChild(tipDiv);              // ← 关键：必须挂载
  let lastHl=null;
  function spkShow(e){
    const svg=(e.target&&typeof e.target.closest==="function")?e.target.closest("svg[data-spark]"):null;
    if(!svg){ if(lastHl){lastHl.setAttribute("opacity","0");lastHl=null;} tipDiv.style.display="none"; return; }
    const raw=svg.getAttribute("data-line"); if(!raw) return;
    const pts=raw.split(",").map(s=>{const a=s.split(":");return{m:a[0],v:a[1],x:parseFloat(a[2]),y:parseFloat(a[3])};});
    const rect=svg.getBoundingClientRect(); if(!rect||!rect.width) return;
    const mx=e.clientX-rect.left;
    let p=pts[0];
    pts.forEach(q=>{ if(Math.abs(q.x-mx)<Math.abs(p.x-mx)) p=q; });   // 最近点吸附
    const hl=svg.querySelector(".spk-hl");
    if(hl){ hl.setAttribute("cx",p.x); hl.setAttribute("cy",p.y); hl.setAttribute("opacity",".9");
            if(lastHl&&lastHl!==hl) lastHl.setAttribute("opacity","0"); lastHl=hl; }
    tipDiv.innerHTML="<b>"+svg.getAttribute("data-nm")+"</b> · "+p.m+"<br>PE = <b style='font-size:14px'>"+parseFloat(p.v).toFixed(2)+"</b><br><span style='opacity:.75;font-size:11px'>来源："+(svg.getAttribute("data-src")||"")+"</span>";
    tipDiv.style.display="block";
    const r=tipDiv.getBoundingClientRect(), pad=10;
    let lx=e.clientX+pad, ly=e.clientY+pad;
    if(lx+r.width>(window.innerWidth||1024)-8) lx=e.clientX-r.width-pad;   // 右边缘翻转
    if(ly+r.height>(window.innerHeight||768)-8) ly=e.clientY-r.height-pad; // 下边缘翻转
    tipDiv.style.left=Math.max(4,lx)+"px"; tipDiv.style.top=Math.max(4,ly)+"px";
  }
  document.addEventListener("mousemove",spkShow,{passive:true});
  document.addEventListener("pointermove",spkShow,{passive:true});
  document.addEventListener("pointerdown",spkShow,{passive:true});
  document.addEventListener("scroll",()=>{tipDiv.style.display="none";},{passive:true,capture:true});
})();
```

### 校验陷阱
- 合成事件 `dispatchEvent` **不做命中测试**，`target` 恒为 dispatch 的元素。测"移出隐藏"必须 dispatch 到 `body`，不能 dispatch 到 svg。
- `mousemove` + `pointermove` 双监听保证浏览器兼容。

---

## 6. 无横向滚动条的自适应布局

### 目标行为
- 表格铺满容器、不出现横向滚动条，同时在常见视口（1280/1366/1440/1920）下内容不被裁切、不重叠。

### 根因与根治
表格列多、单元格 `white-space:nowrap` 时，自然宽度超出容器 → 出现横向滚动条。只改 `overflow-x` 会让内容撑破容器。必须组合拳：

```css
.table-scroll{overflow-x:visible;border:1px solid #dfe6ec;border-radius:8px}
th{white-space:normal;padding:10px 4px;font-size:.95em;line-height:1.25}  /* 表头允许折行 */
td{white-space:nowrap;padding:8px 4px;font-size:.96em}                     /* 数值不换行、收窄内边距 */
```
并在 JS 里把 sparkline 的 `W` 从 124 收到 92（x 坐标按 `W` 自动重算，tooltip 不受影响）。

### 校验
用 Chrome headless 注入测量脚本，检查 `table.scrollWidth===clientWidth`、`wrap.scrollWidth===clientWidth`、每个 `td.scrollWidth<=clientWidth`。四种视口都要过。见 `scripts/render_check.py`。
