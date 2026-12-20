from flask import Flask, request, jsonify, send_file, render_template_string, after_this_request
import yt_dlp
import os
import uuid
import shutil
import tempfile

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Alora Studio | MP3 & MP4 İndirici</title>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" />
  <style>
    :root {
      --bg: #090b10;
      --surface: #12151f;
      --surface-hover: #171b28;
      --border: rgba(255, 255, 255, 0.08);
      --accent: #3b82f6;
      --accent-soft: rgba(59, 130, 246, 0.14);
      --green: #10b981;
      --text: #f1f5f9;
      --muted: #8b95a7;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', system-ui, -apple-system, sans-serif; }

    body {
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
      overflow-x: hidden;
    }

    .navbar {
      max-width: 1180px;
      margin: 0 auto;
      padding: 20px 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid var(--border);
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      font-weight: 800;
      font-size: 1.15rem;
      letter-spacing: -0.3px;
    }

    .brand-dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--green);
      box-shadow: 0 0 12px var(--green);
    }

    .clear-btn {
      background: transparent;
      border: 1px solid var(--border);
      color: var(--muted);
      padding: 7px 14px;
      border-radius: 10px;
      font-size: 0.8rem;
      font-weight: 600;
      cursor: pointer;
      transition: 0.2s;
    }

    .clear-btn:hover { color: var(--text); border-color: rgba(255,255,255,0.22); }

    .hero {
      max-width: 780px;
      margin: 44px auto 30px;
      padding: 0 20px;
      text-align: center;
    }

    .hero h1 {
      font-size: clamp(1.9rem, 4vw, 2.7rem);
      font-weight: 800;
      letter-spacing: -0.8px;
      margin-bottom: 10px;
    }

    .hero p {
      color: var(--muted);
      font-size: 0.95rem;
      margin-bottom: 26px;
    }

    .search-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 8px;
      box-shadow: 0 16px 40px rgba(0,0,0,0.35);
      margin-bottom: 16px;
    }

    .search-input-wrap {
      flex: 1;
      min-width: 220px;
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 0 10px;
    }

    .search-input-wrap i { color: var(--muted); }

    .search-input-wrap input {
      width: 100%;
      background: transparent;
      border: none;
      outline: none;
      color: var(--text);
      font-size: 0.95rem;
      padding: 10px 0;
    }

    .select-box {
      background: #0d1018;
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0 12px;
      height: 42px;
      font-size: 0.84rem;
      font-weight: 600;
      outline: none;
      cursor: pointer;
    }

    .search-btn {
      background: var(--accent);
      color: #fff;
      border: none;
      border-radius: 10px;
      padding: 0 20px;
      height: 42px;
      font-size: 0.88rem;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 7px;
      transition: 0.18s;
    }

    .search-btn:hover { background: #2563eb; }

    .chips {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 8px;
    }

    .chip {
      font-size: 0.78rem;
      color: var(--muted);
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 6px 12px;
      border-radius: 999px;
      cursor: pointer;
      transition: 0.2s;
    }

    .chip:hover { color: var(--text); border-color: rgba(59,130,246,0.5); background: var(--accent-soft); }

    .grid {
      max-width: 1180px;
      margin: 0 auto 100px;
      padding: 0 20px;
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
      gap: 18px;
    }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      transition: transform 0.2s, border-color 0.2s;
    }

    .card:hover {
      transform: translateY(-3px);
      border-color: rgba(255,255,255,0.18);
      background: var(--surface-hover);
    }

    .thumb {
      position: relative;
      aspect-ratio: 16 / 9;
      background: #0d1018;
      overflow: hidden;
    }

    .thumb img { width: 100%; height: 100%; object-fit: cover; }

    .duration {
      position: absolute;
      right: 8px;
      bottom: 8px;
      background: rgba(9, 11, 16, 0.85);
      padding: 3px 7px;
      border-radius: 6px;
      font-size: 0.72rem;
      font-weight: 700;
    }

    .card-body {
      padding: 14px;
      display: flex;
      flex-direction: column;
      flex: 1;
    }

    .card-title {
      font-size: 0.92rem;
      font-weight: 700;
      line-height: 1.38;
      margin-bottom: 6px;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }

    .card-meta {
      font-size: 0.76rem;
      color: var(--muted);
      display: flex;
      gap: 10px;
      margin-bottom: 14px;
    }

    .card-actions {
      margin-top: auto;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
    }

    .dl-btn {
      border: none;
      border-radius: 9px;
      padding: 9px 10px;
      font-size: 0.8rem;
      font-weight: 700;
      color: #fff;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: 0.18s;
    }

    .dl-mp3 { background: #10b981; }
    .dl-mp3:hover { background: #059669; }
    .dl-mp4 { background: #3b82f6; }
    .dl-mp4:hover { background: #2563eb; }
    .dl-btn:disabled { opacity: 0.55; cursor: not-allowed; }

    .state {
      grid-column: 1 / -1;
      text-align: center;
      padding: 46px 20px;
      color: var(--muted);
    }

    .state i { font-size: 2rem; color: var(--accent); margin-bottom: 10px; }

    .queue {
      position: fixed;
      right: 18px;
      bottom: 18px;
      width: 310px;
      max-width: calc(100vw - 36px);
      background: #10131c;
      border: 1px solid var(--border);
      border-radius: 12px;
      box-shadow: 0 20px 50px rgba(0,0,0,0.55);
      overflow: hidden;
      z-index: 50;
    }

    .queue-head {
      padding: 10px 13px;
      font-size: 0.82rem;
      font-weight: 700;
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid var(--border);
      cursor: pointer;
    }

    .queue-list {
      max-height: 200px;
      overflow-y: auto;
      padding: 9px;
      display: flex;
      flex-direction: column;
      gap: 7px;
    }

    .q-row {
      padding: 8px 10px;
      border-radius: 8px;
      background: rgba(255,255,255,0.03);
      border: 1px solid var(--border);
      font-size: 0.76rem;
    }

    .q-top { display: flex; justify-content: space-between; gap: 8px; font-weight: 600; margin-bottom: 2px; }
    .ok { color: #34d399; }
    .wait { color: #fbbf24; }
    .err { color: #f87171; }

    .toast {
      position: fixed;
      left: 50%;
      bottom: 22px;
      transform: translateX(-50%) translateY(80px);
      background: #181c28;
      border: 1px solid var(--border);
      color: var(--text);
      padding: 10px 16px;
      border-radius: 10px;
      font-size: 0.82rem;
      transition: transform 0.25s;
      z-index: 100;
    }
    .toast.show { transform: translateX(-50%) translateY(0); }
  </style>
</head>
<body>

  <nav class="navbar">
    <div class="brand">
      <span class="brand-dot"></span>
      <span>Alora Studio</span>
    </div>
    <button class="clear-btn" onclick="clearQueue()">
      <i class="fa-solid fa-trash-can"></i> Kuyruğu Temizle
    </button>
  </nav>

  <section class="hero">
    <h1>Şarkı Ara, MP3 veya MP4 İndir</h1>
    <p>Sade, hızlı ve kapak gömme destekli YouTube medya indirici.</p>

    <form class="search-bar" id="searchForm">
      <div class="search-input-wrap">
        <i class="fa-solid fa-magnifying-glass"></i>
        <input type="text" id="searchInput" placeholder="Şarkı adı veya sanatçı yaz..." required />
      </div>

      <select class="select-box" id="audioQuality">
        <option value="320" selected>MP3 320 kbps</option>
        <option value="192">MP3 192 kbps</option>
      </select>

      <select class="select-box" id="videoQuality">
        <option value="720" selected>720p MP4</option>
        <option value="1080">1080p MP4</option>
      </select>

      <button type="submit" class="search-btn">
        Ara <i class="fa-solid fa-arrow-right"></i>
      </button>
    </form>

    <div class="chips">
      <span class="chip" onclick="quickSearch('BLOK3 - Sevmeyi Denemedin')">BLOK3 - Sevmeyi Denemedin</span>
      <span class="chip" onclick="quickSearch('Lvbel C5 - Sezen Aksu')">Lvbel C5 - Sezen Aksu</span>
      <span class="chip" onclick="quickSearch('Motive - Ölümsüz')">Motive - Ölümsüz</span>
      <span class="chip" onclick="quickSearch('Gazapizm - Unutulacak Dünler')">Gazapizm - Unutulacak Dünler</span>
    </div>
  </section>

  <main class="grid" id="resultsGrid">
    <div class="state">
      <i class="fa-solid fa-headphones"></i>
      <p>Yukarıdan bir şarkı adı ara.</p>
    </div>
  </main>

  <aside class="queue">
    <div class="queue-head" onclick="toggleQueue()">
      <span><i class="fa-solid fa-download"></i> Kuyruk (<span id="qCount">0</span>)</span>
      <i class="fa-solid fa-chevron-down" id="qIcon"></i>
    </div>
    <div class="queue-list" id="qList">
      <div style="color:var(--muted); font-size:0.76rem; text-align:center; padding:8px;">Henüz işlem yok.</div>
    </div>
  </aside>

  <div class="toast" id="toast"></div>

  <script>
    let queue = [];
    let qOpen = true;

    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.add('show');
      setTimeout(() => t.classList.remove('show'), 3200);
    }

    function toggleQueue() {
      qOpen = !qOpen;
      document.getElementById('qList').style.display = qOpen ? 'flex' : 'none';
      document.getElementById('qIcon').className = qOpen ? 'fa-solid fa-chevron-down' : 'fa-solid fa-chevron-up';
    }

    function clearQueue() {
      queue = [];
      renderQueue();
      showToast('Kuyruk temizlendi.');
    }

    function renderQueue() {
      document.getElementById('qCount').textContent = queue.length;
      const el = document.getElementById('qList');
      if (!queue.length) {
        el.innerHTML = '<div style="color:var(--muted); font-size:0.76rem; text-align:center; padding:8px;">Henüz işlem yok.</div>';
        return;
      }
      el.innerHTML = queue.map(i => `
        <div class="q-row">
          <div class="q-top">
            <span style="white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${escapeHtml(i.title)}</span>
            <span class="${i.cls}">${i.status}</span>
          </div>
          <div style="color:var(--muted); font-size:0.72rem;">${escapeHtml(i.detail)}</div>
        </div>
      `).join('');
    }

    function startDownload(id, title, type) {
      const quality = type === 'mp3'
        ? document.getElementById('audioQuality').value
        : document.getElementById('videoQuality').value;

      const qItem = {
        id: Date.now() + Math.random(),
        title,
        detail: `${type.toUpperCase()} (${quality}) hazırlanıyor...`,
        status: 'İniyor',
        cls: 'wait'
      };
      queue.unshift(qItem);
      renderQueue();
      showToast(`Hazırlanıyor: ${title}`);

      const url = `/api/download?id=${encodeURIComponent(id)}&type=${type}&quality=${encodeURIComponent(quality)}`;

      fetch(url)
        .then(async res => {
          if (!res.ok) {
            const errData = await res.json().catch(() => ({}));
            throw new Error(errData.error || 'İndirme başarısız');
          }
          const disposition = res.headers.get('Content-Disposition') || '';
          const match = disposition.match(/filename="?([^"]+)"?/);
          const filename = match ? match[1] : `${title}.${type}`;
          const blob = await res.blob();
          const link = document.createElement('a');
          link.href = URL.createObjectURL(blob);
          link.download = filename;
          document.body.appendChild(link);
          link.click();
          link.remove();
          URL.revokeObjectURL(link.href);

          qItem.status = 'Tamam';
          qItem.cls = 'ok';
          qItem.detail = `${type.toUpperCase()} indirildi`;
          renderQueue();
          showToast(`İndirildi: ${filename}`);
        })
        .catch(err => {
          qItem.status = 'Hata';
          qItem.cls = 'err';
          qItem.detail = err.message;
          renderQueue();
          showToast(`Hata: ${err.message}`);
        });
    }

    function quickSearch(q) {
      document.getElementById('searchInput').value = q;
      doSearch(q);
    }

    document.getElementById('searchForm').addEventListener('submit', e => {
      e.preventDefault();
      const q = document.getElementById('searchInput').value.trim();
      if (q) doSearch(q);
    });

    async function doSearch(query) {
      const grid = document.getElementById('resultsGrid');
      grid.innerHTML = `<div class="state"><i class="fa-solid fa-spinner fa-spin"></i><p>"${escapeHtml(query)}" aranıyor...</p></div>`;

      try {
        const res = await fetch('/api/search?q=' + encodeURIComponent(query));
        const data = await res.json();

        if (!res.ok || !data.results || !data.results.length) {
          grid.innerHTML = `<div class="state"><i class="fa-solid fa-circle-exclamation"></i><p>${data.error || 'Sonuç bulunamadı.'}</p></div>`;
          return;
        }

        grid.innerHTML = data.results.map(v => `
          <article class="card">
            <div class="thumb">
              <img src="${v.thumbnail}" alt="${escapeHtml(v.title)}" loading="lazy" />
              <span class="duration">${v.duration}</span>
            </div>
            <div class="card-body">
              <h3 class="card-title">${escapeHtml(v.title)}</h3>
              <div class="card-meta">
                <span><i class="fa-solid fa-user"></i> ${escapeHtml(v.channel)}</span>
                <span><i class="fa-solid fa-eye"></i> ${v.views}</span>
              </div>
              <div class="card-actions">
                <button class="dl-btn dl-mp3" onclick="startDownload('${v.id}', '${escapeAttr(v.title)}', 'mp3')">
                  <i class="fa-solid fa-music"></i> MP3 İndir
                </button>
                <button class="dl-btn dl-mp4" onclick="startDownload('${v.id}', '${escapeAttr(v.title)}', 'mp4')">
                  <i class="fa-solid fa-video"></i> MP4 İndir
                </button>
              </div>
            </div>
          </article>
        `).join('');
      } catch (err) {
        grid.innerHTML = `<div class="state"><i class="fa-solid fa-triangle-exclamation"></i><p>Bağlantı hatası oluştu.</p></div>`;
      }
    }

    function escapeHtml(s) {
      return String(s).replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
    }
    function escapeAttr(s) {
      return String(s).replace(/['"\\\\]/g, '');
    }
  </script>
</body>
</html>
"""

def format_duration(seconds):
    if not seconds:
        return "0:00"
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

def format_views(views):
    if not views:
        return "—"
    if views >= 1_000_000:
        return f"{views/1_000_000:.1f}M"
    if views >= 1_000:
        return f"{views/1_000:.0f}B"
    return str(views)

def safe_filename(name):
    keep = "-_.() abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789çğıöşüÇĞİÖŞÜ"
    cleaned = "".join(c for c in name if c in keep).strip()
    return cleaned[:90] or "alora_media"

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/api/search")
def api_search():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"results": []})

    ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "extract_flat": True,
        "noplaylist": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch9:{query}", download=False)
            entries = info.get("entries", []) if info else []
            results = []
            for e in entries:
                vid = e.get("id")
                if not vid:
                    continue
                results.append({
                    "id": vid,
                    "title": e.get("title") or "Adsız Video",
                    "channel": e.get("uploader") or e.get("channel") or "YouTube",
                    "duration": format_duration(e.get("duration")),
                    "views": format_views(e.get("view_count")),
                    "thumbnail": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                })
        return jsonify({"results": results})
    except Exception as ex:
        return jsonify({"error": f"Arama hatası: {str(ex)}"}), 500

@app.route("/api/download")
def api_download():
    vid = request.args.get("id", "").strip()
    dl_type = request.args.get("type", "mp3").lower()
    quality = request.args.get("quality", "320" if dl_type == "mp3" else "720")

    if not vid:
        return jsonify({"error": "Video ID eksik."}), 400

    url = f"https://www.youtube.com/watch?v={vid}"
    tmpdir = tempfile.mkdtemp(prefix="alora_")
    has_ffmpeg = shutil.which("ffmpeg") is not None

    @after_this_request
    def cleanup(response):
        shutil.rmtree(tmpdir, ignore_errors=True)
        return response

    try:
        outtmpl = os.path.join(tmpdir, "%(title)s.%(ext)s")
        if dl_type == "mp3":
            if has_ffmpeg:
                ydl_opts = {
                    "format": "bestaudio/best",
                    "outtmpl": outtmpl,
                    "writethumbnail": True,
                    "noplaylist": True,
                    "quiet": True,
                    "postprocessors": [
                        {
                            "key": "FFmpegExtractAudio",
                            "preferredcodec": "mp3",
                            "preferredquality": quality if quality in ("192", "320") else "192",
                        },
                        {"key": "EmbedThumbnail"},
                        {"key": "FFmpegMetadata"},
                    ],
                }
            else:
                # ffmpeg yoksa en iyi ses dosyasını doğrudan indir
                ydl_opts = {
                    "format": "bestaudio[ext=m4a]/bestaudio/best",
                    "outtmpl": outtmpl,
                    "noplaylist": True,
                    "quiet": True,
                }
        else:
            if has_ffmpeg:
                ydl_opts = {
                    "format": f"bestvideo[height<={quality}][ext=mp4]+bestaudio[ext=m4a]/best[height<={quality}][ext=mp4]/best[ext=mp4]/best",
                    "merge_output_format": "mp4",
                    "outtmpl": outtmpl,
                    "writethumbnail": True,
                    "noplaylist": True,
                    "quiet": True,
                    "postprocessors": [
                        {"key": "EmbedThumbnail"},
                        {"key": "FFmpegMetadata"},
                    ],
                }
            else:
                ydl_opts = {
                    "format": f"best[height<={quality}][ext=mp4]/best[ext=mp4]/best",
                    "outtmpl": outtmpl,
                    "noplaylist": True,
                    "quiet": True,
                }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = safe_filename(info.get("title", "alora_media"))

        # İndirilen gerçek dosyayı bul
        files = [
            f for f in os.listdir(tmpdir)
            if not f.endswith((".webp", ".jpg", ".jpeg", ".png", ".part"))
        ]
        if not files:
            return jsonify({"error": "Dosya oluşturulamadı."}), 500

        filepath = os.path.join(tmpdir, files[0])
        ext = os.path.splitext(files[0])[1] or (".mp3" if dl_type == "mp3" else ".mp4")
        download_name = f"{title}{ext}"

        return send_file(
            filepath,
            as_attachment=True,
            download_name=download_name,
        )
    except Exception as ex:
        return jsonify({"error": str(ex)[:180]}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
