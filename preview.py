#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""本地预览入口：固定从「了解大福」首页启动。

在 PyCharm 里右键本文件 → Run（之后工具栏绿色三角会默认跑它），
或在终端执行：

    python preview.py        # http://127.0.0.1:8000/index.html
    python preview.py 8080   # 换端口

以 dist/ 为站点根目录，因此页面内的相对路径（styles.css、app.js、intel.json）
与线上一致；不会因为当前编辑器打开的是 tracking.html 而跑到「追踪大福」。
按 Ctrl+C 结束。
"""
import functools
import http.server
import socketserver
import sys
import threading
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "dist"
ENTRY = "index.html"


def main() -> int:
    if not (ROOT / ENTRY).exists():
        print(f"找不到 {ROOT / ENTRY}，请先构建 dist/")
        return 1

    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(ROOT)
    )
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        url = f"http://127.0.0.1:{port}/{ENTRY}"
        print(f"预览地址：{url}")
        print("按 Ctrl+C 结束")
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n已停止")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
