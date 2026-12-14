# -*- coding: utf-8 -*-
"""生成可直接双击打开的离线包。

做法：把 intel.json / world-110m-lite.json 转成 <script> 可加载的全局变量，
再在 html 里插入两个 data 脚本，避免 file:// 下 fetch 被 CORS 拦截。

输出：
  build/offline/                       —— 解压即用的目录
  大福竞品情报_离线版_YYYYMMDD.zip      —— 可直接分发

dist/ 本身保持原样（GitHub Pages / 本地服务器仍走 fetch）。
"""
import json, os, re, shutil, sys, zipfile, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
BUILD = os.path.join(ROOT, "build")
OUT = os.path.join(BUILD, "offline")
PAGES = ["index.html", "tracking.html", "comparison.html"]
DATA_SCRIPTS = ['<script src="intel.data.js"></script>', '<script src="world.data.js"></script>',
                 '<script src="supplier.data.js"></script>']


def js_literal(obj):
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    # 防止提前闭合 script，并处理 JS 里的行分隔符
    s = s.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return s


def write_data_js(name, src_json, global_name):
    with open(os.path.join(DIST, src_json), encoding="utf-8") as f:
        obj = json.load(f)
    out = os.path.join(OUT, name)
    with open(out, "w", encoding="utf-8") as f:
        f.write("/* 自动生成，勿手改：离线包数据内联 */\n")
        f.write("window.%s=%s;\n" % (global_name, js_literal(obj)))
    return os.path.getsize(out)


def patch_html(fname):
    path = os.path.join(OUT, fname)
    with open(path, encoding="utf-8", newline="") as f:
        html = f.read()
    if "intel.data.js" in html:
        return False
    # 插到 app.js 之前；没有 app.js 就插到 </body> 前
    for anchor in ('<script src="app.js"', "<script src='app.js'"):
        i = html.find(anchor)
        if i >= 0:
            html = html[:i] + "".join(DATA_SCRIPTS) + html[i:]
            break
    else:
        html = html.replace("</body>", "".join(DATA_SCRIPTS) + "</body>")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(html)
    return True


def main():
    if not os.path.isdir(DIST):
        sys.exit("缺少 dist/ 目录")
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for item in os.listdir(DIST):
        if item.startswith("_") or item.endswith(".zip"):
            continue
        src = os.path.join(DIST, item)
        dst = os.path.join(OUT, item)
        if os.path.isdir(src):
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)

    n1 = write_data_js("intel.data.js", "intel.json", "__INTEL__")
    n2 = write_data_js("world.data.js", "world-110m-lite.json", "__WORLD__")
    n3 = write_data_js("supplier.data.js", "supplier-map.json", "__SUPPLIERMAP__")
    patched = [p for p in PAGES if os.path.exists(os.path.join(OUT, p)) and patch_html(p)]

    stamp = datetime.date.today().strftime("%Y%m%d")
    zip_path = os.path.join(ROOT, "大福竞品情报_离线版_%s.zip" % stamp)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for base, _, files in os.walk(OUT):
            for fn in files:
                full = os.path.join(base, fn)
                rel = os.path.relpath(full, OUT)
                z.write(full, rel)

    total = sum(os.path.getsize(os.path.join(b, f)) for b, _, fs in os.walk(OUT) for f in fs)
    print("离线目录:", OUT)
    print("数据脚本: intel %.0f KB / world %.0f KB / supplier %.0f KB" % (n1 / 1024, n2 / 1024, n3 / 1024))
    print("已插入数据脚本:", ", ".join(patched) or "无")
    print("目录总体积: %.1f MB" % (total / 1024 / 1024))
    print("压缩包:", zip_path, "%.1f MB" % (os.path.getsize(zip_path) / 1024 / 1024))


if __name__ == "__main__":
    main()
