from flask import Flask, request, Response, jsonify, render_template_string
import requests
import yt_dlp

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Alora MP3 İndir | HD Medya Merkezi</title>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" />
  <style>
    :root {
      --bg-1: #0b0614;
      --bg-2: #160a1e;
      --card: rgba(24, 18, 36, 0.85);
      --card-border: rgba(255, 255, 255, 0.08);
      --accent: #ef4444;
      --accent-glow: rgba(239, 68, 68, 0.35);
      --green: #10b981;
      --blue: #3b82f6;
      --text: #f8fafc;
      --muted: #94a3b8;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', system-ui, sans-serif; }

    body {
      background: radial-gradient(circle at 20% 0%, #3b0d24 0%, var(--bg-2) 38%, var(--bg-1) 100%);
      color: var(--text);
      min-height: 100vh;
      overflow-x: hidden;
    }

    /* Üst Bilgi Çubuğu */
    .topbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      padding: 14px 28px;
      background: rgba(11, 6, 20, 0.65);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--card-border);
    }

    .status-pills, .action-pills { display: flex; gap: 8px; flex-wrap: wrap; }

    .pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid var(--card-border);
      color: #e2e8f0;
    }

    .pill.ready i { color: var(--green); }
    .pill.cover i { color: #38bdf8; }
    .pill.btn { cursor: pointer; transition: 0.2s; }
    .pill.btn:hover { background: rgba(255, 255, 255, 0.14); transform: translateY(-1px); }

    /* Hero / Başlık Alanı */
    .hero {
      max-width: 980px;
      margin: 42px auto 24px;
      padding: 0 20px;
      text-align: center;
    }

    .brand-row {
      display: inline-flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 8px;
    }

    .brand-icon {
      width: 44px;
      height: 32px;
      background: linear-gradient(135deg, #ff2a4b, #dc2626);
      border-radius: 9px;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 0 22px var(--accent-glow);
      animation: pulse 2.4s infinite;
    }

    @keyframes pulse {
      0%, 100% { transform: scale(1); }
      50% { transform: scale(1.06); }
    }

    .brand-title {
      font-size: clamp(1.9rem, 4vw, 2.7rem);
      font-weight: 800;
      letter-spacing: -0.5px;
    }

    .version-badge {
      font-size: 0.72rem;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 999px;
      background: rgba(239, 68, 68, 0.18);
      color: #fca5a5;
      border: 1px solid rgba(239, 68, 68, 0.35);
    }

    .subtitle {
      color: var(--muted);
      font-size: 0.96rem;
      margin-bottom: 26px;
    }

    /* Arama ve Kalite Barı */
    .search-wrapper {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      justify-content: center;
      align-items: center;
      margin-bottom: 20px;
    }

    .search-box {
      flex: 1;
      min-width: 280px;
      max-width: 560px;
      display: flex;
      align-items: center;
      background: rgba(15, 10, 26, 0.85);
      border: 1px solid rgba(255, 255, 255, 0.12);
      border-radius: 999px;
      padding: 6px 6px 6px 18px;
      box-shadow: 0 12px 35px rgba(0, 0, 0, 0.35);
      transition: border-color 0.2s, box-shadow 0.2s;
    }

    .search-box:focus-within {
      border-color: var(--accent);
      box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.18);
    }

    .search-box i { color: var(--muted); margin-right: 10px; }

    .search-box input {
      flex: 1;
      background: transparent;
      border: none;
      outline: none;
      color: var(--text);
      font-size: 0.96rem;
    }

    .search-btn {
      background: linear-gradient(135deg, #f43f5e, #dc2626);
      color: white;
      border: none;
      border-radius: 999px;
      padding: 10px 22px;
      font-weight: 700;
      font-size: 0.9rem;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 7px;
      transition: 0.2s;
    }

    .search-btn:hover { transform: scale(1.03); filter: brightness(1.08); }

    .select-pill {
      background: rgba(15, 10, 26, 0.85);
      color: var(--text);
      border: 1px solid rgba(255, 255, 255, 0.12);
      border-radius: 999px;
      padding: 12px 16px;
      font-size: 0.88rem;
      font-weight: 600;
      outline: none;
      cursor: pointer;
    }

    /* Popüler Şarkılar */
    .popular {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      align-items: center;
      gap: 8px;
      margin-bottom: 30px;
    }

    .popular-label {
      font-size: 0.82rem;
      color: #fca5a5;
      font-weight: 600;
      margin-right: 4px;
    }

    .chip {
      padding: 6px 13px;
      border-radius: 999px;
      font-size: 0.8rem;
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid var(--card-border);
      color: #e2e8f0;
      cursor: pointer;
      transition: 0.2s;
    }

    .chip:hover {
      background: rgba(239, 68, 68, 0.2);
      border-color: rgba(239, 68, 68, 0.45);
      transform: translateY(-2px);
    }

    /* Sonuç Kartları Grid */
    .grid {
      max-width: 1180px;
      margin: 0 auto 90px;
      padding: 0 20px;
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
      gap: 20px;
    }

    .card {
      background: var(--card);
      border: 1px solid var(--card-border);
      border-radius: 16px;
      overflow: hidden;
      backdrop-filter: blur(10px);
      display: flex;
      flex-direction: column;
      transition: transform 0.25s, border-color 0.25s, box-shadow 0.25s;
      animation: fadeUp 0.4s ease both;
    }

    @keyframes fadeUp {
      from { opacity: 0; transform: translateY(16px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .card:hover {
      transform: translateY(-5px);
      border-color: rgba(239, 68, 68, 0.4);
      box-shadow: 0 18px 40px rgba(0, 0, 0, 0.45);
    }

    .thumb-wrap {
      position: relative;
      aspect-ratio: 16 / 9;
      background: #0f0a1a;
      overflow: hidden;
    }

    .thumb-wrap img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      transition: transform 0.35s;
    }

    .card:hover .thumb-wrap img { transform: scale(1.05); }

    .duration-badge {
      position: absolute;
      right: 10px;
      bottom: 10px;
      background: rgba(0, 0, 0, 0.8);
      padding: 3px 8px;
      border-radius: 6px;
      font-size: 0.75rem;
      font-weight: 700;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }

    .card-body {
      padding: 14px;
      display: flex;
      flex-direction: column;
      flex: 1;
    }

    .video-title {
      font-size: 0.96rem;
      font-weight: 700;
      line-height: 1.35;
      margin-bottom: 6px;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }

    .meta {
      font-size: 0.78rem;
      color: var(--muted);
      margin-bottom: 14px;
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }

    .card-actions {
      margin-top: auto;
      display: flex;
      gap: 8px;
    }

    .btn-dl {
      flex: 1;
      border: none;
      border-radius: 10px;
      padding: 9px 10px;
      font-size: 0.82rem;
      font-weight: 700;
      color: white;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: 0.2s;
    }

    .btn-mp3 { background: linear-gradient(135deg, #10b981, #059669); }
    .btn-mp4 { background: linear-gradient(135deg, #3b82f6, #2563eb); }
    .btn-more {
      width: 38px;
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid var(--card-border);
      color: var(--text);
      border-radius: 10px;
      cursor: pointer;
    }

    .btn-dl:hover, .btn-more:hover { filter: brightness(1.12); transform: translateY(-1px); }

    /* Sağ Alt İndirme Kuyruğu */
    .queue-panel {
      position: fixed;
      right: 20px;
      bottom: 20px;
      width: 320px;
      max-width: calc(100vw - 40px);
      background: rgba(17, 13, 28, 0.94);
      backdrop-filter: blur(14px);
      border: 1px solid rgba(255, 255, 255, 0.12);
      border-radius: 14px;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6);
      overflow: hidden;
      z-index: 50;
    }

    .queue-header {
      padding: 12px 14px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: rgba(255, 255, 255, 0.04);
      font-size: 0.88rem;
      font-weight: 700;
      cursor: pointer;
    }

    .queue-list {
      max-height: 220px;
      overflow-y: auto;
      padding: 10px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .queue-item {
      background: rgba(255, 255, 255, 0.04);
      border: 1px solid rgba(255, 255, 255, 0.07);
      border-radius: 10px;
      padding: 9px 10px;
      font-size: 0.8rem;
    }

    .queue-item-top {
      display: flex;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 4px;
      font-weight: 600;
    }

    .badge-ok { color: #34d399; }
    .badge-wait { color: #fbbf24; }
    .badge-err { color: #f87171; }

    /* Yükleniyor Animasyonu */
    .loader {
      grid-column: 1 / -1;
      text-align: center;
      padding: 40px 20px;
      color: var(--muted);
    }

    .loader i { font-size: 2rem; color: var(--accent); margin-bottom: 10px; }

    /* Modal / Bilgi Kutusu */
    .toast {
      position: fixed;
      left: 50%;
      bottom: 24px;
      transform: translateX(-50%) translateY(80px);
      background: #1e1b2e;
      border: 1px solid rgba(255, 255, 255, 0.14);
      color: white;
      padding: 11px 18px;
      border-radius: 12px;
      font-size: 0.86rem;
      box-shadow: 0 12px 30px rgba(0,0,0,0.45);
      transition: transform 0.25s;
      z-index: 100;
    }
    .toast.show { transform: translateX(-50%) translateY(0); }
  </style>
</head>
<body>

  <!-- Üst Çubuk -->
  <header class="topbar">
    <div class="status-pills">
      <span class="pill ready"><i class="fa-solid fa-circle-dot"></i> Hazır</span>
      <span class="pill cover"><i class="fa-solid fa-image"></i> Kapak Gömme Aktif</span>
    </div>
    <div class="action-pills">
      <button class="pill btn" onclick="showToast('İpucu: Şarkı veya sanatçı adı yazıp Ara butonuna bas.')">
        <i class="fa-solid fa-wand-magic-sparkles"></i> Kullanım
      </button>
      <button class="pill btn" onclick="clearQueue()">
        <i class="fa-solid fa-trash-can"></i> Kuyruğu Temizle
      </button>
    </div>
  </header>

  <!-- Hero & Arama -->
  <section class="hero">
    <div class="brand-row">
      <div class="brand-icon"><i class="fa-solid fa-play"></i></div>
      <h1 class="brand-title">Alora MP3 İndir</h1>
      <span class="version-badge">v2.0</span>
    </div>
    <p class="subtitle">Hızlı YouTube arama, MP3 HD (320kbps), FLAC, WAV, OPUS ve 4K MP4 arayüzü</p>

    <form class="search-wrapper" id="searchForm">
      <div class="search-box">
        <i class="fa-solid fa-magnifying-glass"></i>
        <input type="text" id="searchInput" placeholder="Şarkı veya sanatçı ara..." required />
        <button type="submit" class="search-btn">
          Ara <i class="fa-solid fa-arrow-right"></i>
        </button>
      </div>

      <select class="select-pill" id="audioQuality">
        <option value="MP3 192">MP3 192 kbps</option>
        <option value="MP3 320" selected>MP3 320 kbps</option>
        <option value="FLAC">FLAC (Kayıpsız)</option>
        <option value="WAV">WAV</option>
        <option value="OPUS">OPUS</option>
      </select>

      <select class="select-pill" id="videoQuality">
        <option value="4K">4K MP4</option>
        <option value="1080p" selected>1080p Full HD</option>
        <option value="720p">720p HD</option>
      </select>
    </form>

    <div class="popular">
      <span class="popular-label"><i class="fa-solid fa-fire"></i> Popüler Şarkılar:</span>
      <span class="chip" onclick="quickSearch('BLOK3 - Sevmedim Seni')">BLOK3 - Sevmedim Seni</span>
      <span class="chip" onclick="quickSearch('Semiraminta - Sürgün')">Semiraminta - Sürgün</span>
      <span class="chip" onclick="quickSearch('Lvbel C5 - Sezen Aksu')">Lvbel C5 - Sezen Aksu</span>
      <span class="chip" onclick="quickSearch('Motive - Ölümsüz')">Motive - Ölümsüz</span>
      <span class="chip" onclick="quickSearch('Gazapizm - Unutulacak Dünler')">Gazapizm - Unutulacak Dünler</span>
      <span class="chip" onclick="quickSearch('The Weeknd - Blinding Lights')">The Weeknd - Blinding Lights</span>
    </div>
  </section>

  <!-- Arama Sonuçları -->
  <main class="grid" id="resultsGrid">
    <div class="loader">
      <i class="fa-brands fa-youtube"></i>
      <p>Yukarıdan bir şarkı adı ara veya popüler çiplerden birine tıkla.</p>
    </div>
  </main>

  <!-- Sağ Alt İndirme Kuyruğu -->
  <aside class="queue-panel">
    <div class="queue-header" onclick="toggleQueue()">
      <span><i class="fa-solid fa-download"></i> İndirme Kuyruğu (<span id="queueCount">0</span>)</span>
      <i class="fa-solid fa-chevron-down" id="queueChevron"></i>
    </div>
    <div class="queue-list" id="queueList">
      <div style="color:#94a3b8; font-size:0.78rem; text-align:center; padding:8px;">
        Henüz kuyrukta işlem yok.
      </div>
    </div>
  </aside>

  <div class="toast" id="toast"></div>

  <script>
    let queue = [];
    let queueOpen = true;

    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.add('show');
      setTimeout(() => t.classList.remove('show'), 3200);
    }

    function toggleQueue() {
      queueOpen = !queueOpen;
      document.getElementById('queueList').style.display = queueOpen ? 'flex' : 'none';
      document.getElementById('queueChevron').className = queueOpen ? 'fa-solid fa-chevron-down' : 'fa-solid fa-chevron-up';
    }

    function clearQueue() {
      queue = [];
      renderQueue();
      showToast('Kuyruk temizlendi.');
    }

    function renderQueue() {
      document.getElementById('queueCount').textContent = queue.length;
      const list = document.getElementById('queueList');
      if (queue.length === 0) {
        list.innerHTML = '<div style="color:#94a3b8; font-size:0.78rem; text-align:center; padding:8px;">Henüz kuyrukta işlem yok.</div>';
        return;
      }
      list.innerHTML = queue.map(item => `
        <div class="queue-item">
          <div class="queue-item-top">
            <span style="white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${item.title}</span>
            <span class="${item.cls}">${item.status}</span>
          </div>
          <div style="color:#94a3b8; font-size:0.74rem;">${item.format}</div>
        </div>
      `).join('');
    }

    function addToQueue(title, format, watchUrl) {
      queue.unshift({
        title,
        format,
        status: 'Hazır',
        cls: 'badge-ok'
      });
      renderQueue();
      showToast(`Kuyruğa eklendi: ${title} (${format})`);
      if (watchUrl) {
        window.open(watchUrl, '_blank');
      }
    }

    function quickSearch(query) {
      document.getElementById('searchInput').value = query;
      doSearch(query);
    }

    document.getElementById('searchForm').addEventListener('submit', (e) => {
      e.preventDefault();
      const q = document.getElementById('searchInput').value.trim();
      if (q) doSearch(q);
    });

    async function doSearch(query) {
      const grid = document.getElementById('resultsGrid');
      grid.innerHTML = `
        <div class="loader">
          <i class="fa-solid fa-spinner fa-spin"></i>
          <p>"${query}" için YouTube sonuçları getiriliyor...</p>
        </div>
      `;

      try {
        const res = await fetch('/api/search?q=' + encodeURIComponent(query));
        const data = await res.json();

        if (!res.ok || !data.results || data.results.length === 0) {
          grid.innerHTML = `
            <div class="loader">
              <i class="fa-solid fa-triangle-exclamation"></i>
              <p>${data.error || 'Sonuç bulunamadı.'}</p>
            </div>
          `;
          return;
        }

        const audioFmt = document.getElementById('audioQuality').value;
        const videoFmt = document.getElementById('videoQuality').value;

        grid.innerHTML = data.results.map(v => `
          <article class="card">
            <div class="thumb-wrap">
              <img src="${v.thumbnail}" alt="${escapeHtml(v.title)}" loading="lazy" />
              <span class="duration-badge"><i class="fa-regular fa-clock"></i> ${v.duration}</span>
            </div>
            <div class="card-body">
              <h3 class="video-title">${escapeHtml(v.title)}</h3>
              <div class="meta">
                <span><i class="fa-solid fa-user"></i> ${escapeHtml(v.channel)}</span>
                <span><i class="fa-solid fa-eye"></i> ${v.views}</span>
              </div>
              <div class="card-actions">
                <button class="btn-dl btn-mp3" onclick="addToQueue('${escapeAttr(v.title)}', '${audioFmt}', '${v.url}')">
                  <i class="fa-solid fa-music"></i> ${audioFmt}
                </button>
                <button class="btn-dl btn-mp4" onclick="addToQueue('${escapeAttr(v.title)}', '${videoFmt}', '${v.url}')">
                  <i class="fa-solid fa-video"></i> ${videoFmt}
                </button>
                <button class="btn-more" title="YouTube'da Aç" onclick="window.open('${v.url}', '_blank')">
                  <i class="fa-solid fa-arrow-up-right-from-square"></i>
                </button>
              </div>
            </div>
          </article>
        `).join('');
      } catch (err) {
        grid.innerHTML = `
          <div class="loader">
            <i class="fa-solid fa-circle-xmark"></i>
            <p>Arama sırasında bağlantı hatası oluştu.</p>
          </div>
        `;
      }
    }

    function escapeHtml(str) {
      return String(str).replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
    }
    function escapeAttr(str) {
      return String(str).replace(/['"]/g, '');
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
                    "url": f"https://www.youtube.com/watch?v={vid}"
                })
        return jsonify({"results": results})
    except Exception as ex:
        return jsonify({"error": f"Arama hatası: {str(ex)}"}), 500

@app.route("/download")
def download():
    url = request.args.get("url", "").strip()
    fmt = request.args.get("format", "mp3").lower()
    if fmt not in ("mp3", "mp4"):
        fmt = "mp3"

    if not url or not (url.startswith("http://") or url.startswith("https://")):
        return jsonify({"error": "Geçerli bir doğrudan http/https medya bağlantısı gir."}), 400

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
        return jsonify({"error": f"İndirme başarısız: {e}"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
