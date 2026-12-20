from flask import Flask, request, Response, render_template_string
import requests

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Alora | Medya İndirici</title>
  <style>
    :root {
      --bg: #0b0f19;
      --card: #131a2a;
      --accent: #6366f1;
      --accent-hover: #4f46e5;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --border: #1e293b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, sans-serif; }
    body {
      background: radial-gradient(circle at top, #1e1b4b 0%, var(--bg) 55%);
      color: var(--text);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }
    .container {
      width: 100%; max-width: 520px; background: var(--card);
      border: 1px solid var(--border); border-radius: 18px;
      padding: 32px 24px; box-shadow: 0 20px 50px rgba(0,0,0,0.45); text-align: center;
    }
    .brand {
      font-size: 2rem; font-weight: 800; letter-spacing: 1px; margin-bottom: 6px;
      background: linear-gradient(90deg, #818cf8, #c084fc);
      -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .subtitle { color: var(--muted); font-size: 0.95rem; margin-bottom: 24px; }
    input[type="url"] {
      width: 100%; padding: 14px 16px; border-radius: 10px;
      border: 1px solid var(--border); background: #0f1523;
      color: var(--text); font-size: 0.95rem; outline: none; margin-bottom: 12px;
    }
    .format-row { display: flex; gap: 10px; margin-bottom: 14px; }
    .format-btn {
      flex: 1; padding: 11px; border-radius: 10px; border: 1px solid var(--border);
      background: #0f1523; color: var(--muted); font-weight: 600; cursor: pointer;
    }
    .format-btn.active {
      background: rgba(99, 102, 241, 0.18); border-color: var(--accent); color: #c7d2fe;
    }
    button[type="submit"] {
      width: 100%; padding: 14px; border: none; border-radius: 10px;
      background: var(--accent); color: white; font-size: 1rem; font-weight: 700; cursor: pointer;
    }
    button[type="submit"]:hover { background: var(--accent-hover); }
    .status { margin-top: 16px; font-size: 0.9rem; color: #fca5a5; }
    footer { margin-top: 22px; color: var(--muted); font-size: 0.8rem; }
  </style>
</head>
<body>
  <div class="container">
    <div class="brand">ALORA</div>
    <p class="subtitle">Hızlı Medya İndirme Paneli</p>
    <form action="/download" method="GET">
      <input type="url" name="url" placeholder="Doğrudan MP3 / MP4 bağlantısını yapıştır..." required />
      <div class="format-row">
        <button type="button" class="format-btn active" onclick="setFormat('mp3', this)">MP3 (Ses)</button>
        <button type="button" class="format-btn" onclick="setFormat('mp4', this)">MP4 (Video)</button>
      </div>
      <input type="hidden" name="format" id="formatInput" value="mp3" />
      <button type="submit">İndir</button>
    </form>
    {% if error %}
      <div class="status">{{ error }}</div>
    {% endif %}
  </div>
  <footer>© 2026 Alora</footer>
  <script>
    function setFormat(fmt, el) {
      document.getElementById('formatInput').value = fmt;
      document.querySelectorAll('.format-btn').forEach(b => b.classList.remove('active'));
      el.classList.add('active');
    }
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/download")
def download():
    url = request.args.get("url", "").strip()
    fmt = request.args.get("format", "mp3").lower()
    if fmt not in ("mp3", "mp4"):
        fmt = "mp3"

    if not url or not (url.startswith("http://") or url.startswith("https://")):
        return render_template_string(HTML_PAGE, error="Geçerli bir http/https bağlantısı gir.")

    try:
        r = requests.get(url, stream=True, timeout=15)
        r.raise_for_status()
        content_type = "audio/mpeg" if fmt == "mp3" else "video/mp4"
        filename = f"alora_media.{fmt}"
        return Response(
            r.iter_content(chunk_size=8192),
            content_type=content_type,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )
    except Exception as e:
        return render_template_string(HTML_PAGE, error=f"İndirme başarısız: {e}")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
