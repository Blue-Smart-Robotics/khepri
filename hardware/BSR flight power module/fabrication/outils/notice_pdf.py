# -*- coding: utf-8 -*-
"""notice_pdf.py <dossier montage> : NOTICE_DE_MONTAGE.md -> NOTICE_DE_MONTAGE.pdf (pandoc puis Chrome)"""
import sys, os, subprocess, re
D = os.path.abspath(sys.argv[1]); css = """
@page{size:A4;margin:16mm 16mm 18mm}*{box-sizing:border-box}
body{font:11pt/1.42 "Liberation Sans",Arial,sans-serif;color:#1b1f24;margin:0}
h1{font-size:21pt;line-height:1.2;margin:0 0 8pt}h2{font-size:14.5pt;margin:16pt 0 6pt;padding-top:7pt;border-top:1.5pt solid #1b1f24;break-after:avoid}h3{break-after:avoid}
p{margin:0 0 7pt}ul,ol{margin:0 0 8pt;padding-left:19pt}li{margin:0 0 4pt}li>p{margin:0 0 4pt}
table{border-collapse:collapse;width:99.5%;margin:4pt 0 10pt;font-size:10pt;break-inside:avoid}th{background:#e9ecef;text-align:left}th,td{border:.6pt solid #b5bcc4;padding:4pt 6pt;vertical-align:top}
figure{margin:6pt 0 10pt;text-align:center;break-inside:avoid}figure img{max-width:100%;max-height:92mm}figcaption{font-size:9.5pt;color:#555;margin-top:2pt}
a{color:#1b1f24;text-decoration:none}code{font-family:"Liberation Mono",monospace;font-size:9.5pt}
"""
h = subprocess.run(["pandoc", "-f", "markdown-yaml_metadata_block+implicit_figures", "-t", "html5", "--metadata", "lang=fr", f"{D}/NOTICE_DE_MONTAGE.md"], capture_output=True, text=True, check=True).stdout
open(f"{D}/_n.html", "w").write(f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Notice de montage KHEPRI r28</title><style>{css}</style></head><body>{h}</body></html>')
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={D}/NOTICE_DE_MONTAGE.pdf", f"file://{D}/_n.html"], capture_output=True); os.remove(f"{D}/_n.html"); print(os.path.getsize(f"{D}/NOTICE_DE_MONTAGE.pdf")//1024, "ko")
