#!/usr/bin/env python3
import os
import html
from datetime import datetime, timezone

repo_dir = os.path.dirname(os.path.abspath(__file__))
codename = "trixie"
packages_file = os.path.join(repo_dir, "dists", codename, "main", "binary-amd64", "Packages")
output_html = os.path.join(repo_dir, "index.html")
updated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

with open(packages_file, "r", encoding="utf-8") as f:
    content = f.read().strip()

sep = chr(10) * 2
blocks = [b for b in content.split(sep) if b.strip()]
rows = []
total_size = 0

def human_size(num):
    for unit in ["B", "KiB", "MiB", "GiB"]:
        if num < 1024.0:
            return f"{num:.1f} {unit}" if unit != "B" else f"{int(num)} B"
        num /= 1024.0
    return f"{num:.1f} TiB"

for b in blocks:
    meta = {}
    for line in b.splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    name = meta.get("Package", "")
    ver = meta.get("Version", "")
    arch = meta.get("Architecture", "")
    size = int(meta.get("Size", "0"))
    filename = meta.get("Filename", "")
    desc_lines = meta.get("Description", "").splitlines()
    desc = desc_lines[0] if desc_lines else ""
    total_size += size
    rows.append(
        f'<tr>'
        f'<td class="pkg-name"><a href="{html.escape(filename)}">{html.escape(name)}</a></td>'
        f'<td class="mono">{html.escape(ver)}</td>'
        f'<td><span class="badge">{html.escape(arch)}</span></td>'
        f'<td class="mono right">{human_size(size)}</td>'
        f'<td class="desc">{html.escape(desc)}</td>'
        f'</tr>'
    )

html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>CutefishOS Ubuntu/Debian APT Repository</title>
  <style>
    :root {{
      --mint-green: #87cf3e;
      --mint-dark: #2c3531;
      --mint-header: #1e2421;
      --bg: #f5f7f6;
      --card: #ffffff;
      --border: #dce3df;
      --text: #222926;
      --muted: #5c6b64;
      --link: #2f7d32;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Ubuntu, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }}
    header {{
      background: var(--mint-header);
      color: #fff;
      border-bottom: 4px solid var(--mint-green);
      padding: 24px 20px;
    }}
    .container {{ max-width: 1120px; margin: 0 auto; }}
    .header-top {{
      display: flex; flex-wrap: wrap; justify-content: space-between;
      align-items: center; gap: 12px;
    }}
    h1 {{
      margin: 0; font-size: 1.5rem; font-weight: 600;
      display: flex; align-items: center; gap: 10px;
    }}
    .dot {{
      width: 12px; height: 12px; border-radius: 50%;
      background: var(--mint-green); display: inline-block;
    }}
    .subtitle {{ margin: 6px 0 0; color: #b7c4be; font-size: 0.92rem; }}
    .meta-pills {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .pill {{
      background: rgba(255,255,255,0.08);
      border: 1px solid rgba(255,255,255,0.16);
      padding: 4px 10px; border-radius: 4px;
      font-size: 0.82rem; font-family: monospace;
    }}
    main {{ padding: 24px 20px 48px; }}
    .card {{
      background: var(--card); border: 1px solid var(--border);
      border-radius: 6px; padding: 18px 20px; margin-bottom: 22px;
      box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }}
    .card h2 {{
      margin: 0 0 10px; font-size: 1.05rem; color: var(--mint-dark);
      border-bottom: 1px solid var(--border); padding-bottom: 8px;
      display: flex; justify-content: space-between; align-items: center;
    }}
    pre {{
      background: #1b201e; color: #e6f0ec;
      padding: 14px 16px; border-radius: 5px;
      overflow-x: auto; font-size: 0.85rem; margin: 10px 0 0;
    }}
    .copy-btn {{
      background: var(--mint-green); color: #111; border: none;
      border-radius: 4px; padding: 4px 10px;
      font-size: 0.78rem; font-weight: 600; cursor: pointer;
    }}
    .copy-btn:hover {{ opacity: 0.9; }}
    .dir-links {{
      display: flex; gap: 12px; flex-wrap: wrap;
      font-family: monospace; font-size: 0.88rem;
    }}
    .dir-links a {{
      color: var(--link); text-decoration: none; padding: 4px 8px;
      background: #eef5f0; border-radius: 4px; border: 1px solid #d2e4d6;
    }}
    .dir-links a:hover {{ text-decoration: underline; }}
    .search-bar {{
      width: 100%; padding: 9px 12px; border: 1px solid var(--border);
      border-radius: 4px; font-size: 0.92rem; margin-bottom: 12px;
    }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.88rem; }}
    th {{
      text-align: left; background: #eef2f0; color: var(--mint-dark);
      padding: 9px 10px; border-bottom: 2px solid var(--border); font-weight: 600;
    }}
    td {{ padding: 8px 10px; border-bottom: 1px solid var(--border); vertical-align: top; }}
    tr:hover td {{ background: #f8fbf9; }}
    .pkg-name a {{
      color: var(--link); font-weight: 600;
      text-decoration: none; font-family: monospace;
    }}
    .pkg-name a:hover {{ text-decoration: underline; }}
    .mono {{ font-family: monospace; }}
    .right {{ text-align: right; white-space: nowrap; }}
    .badge {{
      background: #e5ece8; color: #2c3531; padding: 2px 6px;
      border-radius: 3px; font-family: monospace; font-size: 0.78rem;
    }}
    .desc {{ color: var(--muted); }}
    footer {{
      text-align: center; color: var(--muted); font-size: 0.82rem;
      padding: 16px; border-top: 1px solid var(--border);
    }}
  </style>
</head>
<body>
  <header>
    <div class="container">
      <div class="header-top">
        <div>
          <h1><span class="dot"></span> CutefishOS APT Package Repository</h1>
          <p class="subtitle">Index of /cutefish-apt &mdash; Unofficial compiled packages maintained by alifc105</p>
        </div>
        <div class="meta-pills">
          <span class="pill">Suite: {codename}</span>
          <span class="pill">Component: main</span>
          <span class="pill">Arch: amd64</span>
          <span class="pill">{len(blocks)} packages ({human_size(total_size)})</span>
        </div>
      </div>
    </div>
  </header>

  <main class="container">
    <section class="card">
      <h2>
        <span>Quick APT Setup</span>
        <button class="copy-btn" onclick="copySetup()">Copy Commands</button>
      </h2>
      <pre id="setup-cmd">curl -fsSL https://alifc105.github.io/cutefish-apt/cutefish-archive-keyring.gpg | sudo tee /usr/share/keyrings/cutefish-archive-keyring.gpg >/dev/null
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/cutefish-archive-keyring.gpg] https://alifc105.github.io/cutefish-apt {codename} main" | sudo tee /etc/apt/sources.list.d/cutefish.list
sudo apt update &amp;&amp; sudo apt install -y cutefish-desktop</pre>
    </section>

    <section class="card">
      <h2><span>Repository Metadata &amp; Raw Files</span></h2>
      <div class="dir-links">
        <a href="dists/{codename}/InRelease">dists/{codename}/InRelease</a>
        <a href="dists/{codename}/Release">dists/{codename}/Release</a>
        <a href="dists/{codename}/Release.gpg">dists/{codename}/Release.gpg</a>
        <a href="dists/{codename}/main/binary-amd64/Packages">Packages</a>
        <a href="dists/{codename}/main/binary-amd64/Packages.gz">Packages.gz</a>
        <a href="cutefish-archive-keyring.gpg">cutefish-archive-keyring.gpg</a>
        <a href="cutefish-archive-keyring.asc">cutefish-archive-keyring.asc</a>
      </div>
    </section>

    <section class="card">
      <h2><span>Package Index ({len(blocks)} packages)</span></h2>
      <input type="text" id="filter" class="search-bar" placeholder="Filter packages by name or description (e.g., compositor, terminal, ghostty)..." onkeyup="filterTable()" />
      <div class="table-wrap">
        <table id="pkg-table">
          <thead>
            <tr>
              <th>Package</th>
              <th>Version</th>
              <th>Arch</th>
              <th class="right">Size</th>
              <th>Description</th>
            </tr>
          </thead>
          <tbody>
            {"".join(rows)}
          </tbody>
        </table>
      </div>
    </section>
  </main>

  <footer>
    Generated automatically from <code>reprepro</code> metadata &bull; Last updated: {updated_at} &bull; Hosted on GitHub Pages
  </footer>

  <script>
    function copySetup() {{
      const text = document.getElementById('setup-cmd').innerText;
      navigator.clipboard.writeText(text);
      const btn = document.querySelector('.copy-btn');
      btn.innerText = 'Copied!';
      setTimeout(() => btn.innerText = 'Copy Commands', 1800);
    }}
    function filterTable() {{
      const q = document.getElementById('filter').value.toLowerCase();
      const rows = document.querySelectorAll('#pkg-table tbody tr');
      rows.forEach(r => {{
        r.style.display = r.innerText.toLowerCase().includes(q) ? '' : 'none';
      }});
    }}
  </script>
</body>
</html>
"""

with open(output_html, "w", encoding="utf-8") as f:
    f.write(html_doc)

print(f"Berhasil membuat {{output_html}} ({{len(blocks)}} paket, total {{human_size(total_size)}})")
