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
  <title>Alora Studio | Medya & Ses Merkezi</title>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" />
  <style>
    :root {
      --bg: #07090e;
      --surface: rgba(16, 20, 30, 0.78);
      --surface-solid: #10141e;
      --border: rgba(255, 255, 255, 0.08);
      --cyan: #06b6d4;
      --cyan-glow: rgba(6, 182, 212, 0.28);
      --violet: #8b5cf6;
      --emerald: #10b981;
      --rose: #f43f5e;
      --text: #f1f5f9;
      --muted: #8b95a5;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; }

    body {
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
      overflow-x: hidden;
      background-image:
        radial-gradient(ellipse 70% 45% at 15% -10%, rgba(139, 92, 246, 0.22), transparent),
        radial-gradient(ellipse 60% 40% at 85% 5%, rgba(6, 182, 212, 0.18), transparent);
    }

    /* İnce Üst Navigasyon */
    .navbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 16px 28px;
      border-bottom: 1px solid var(--border);
      background: rgba(7, 9, 14, 0.72);
      backdrop-filter: blur(16px);
      position: sticky;
      top: 0;
      z-index: 40;
    }

    .logo {
      display: flex;
      align-items: center;
      gap: 10px;
      font-weight: 800;
      font-size: 1.15rem;
      letter-spacing: 0.4px;
    }

    .logo-mark {
      width: 34px;
      height: 34px;
      border-radius: 10px;
      background: linear-gradient(135deg, var(--cyan), var(--violet));
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 0 18px var(--cyan-glow);
    }

    .nav-right {
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .badge {
      font-size: 0.76rem;
      font-weight: 600;
      padding: 6px 12px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: rgba(255, 255, 255, 0.04);
      color: #cbd5e1;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }

    .badge.live i { color: var(--emerald); font-size: 0.6rem; }

    /* Hero */
    .hero {
      max-width: 860px;
      margin: 48px auto 32px;
      padding: 0 20px;
      text-align: center;
    }

    .hero h1 {
      font-size: clamp(2rem, 4.5vw, 3.1rem);
      font-weight: 800;
      letter-spacing: -1px;
      line-height: 1.12;
      margin-bottom: 12px;
    }

    .hero h1 span {
      background: linear-gradient(90deg, #22d3ee, #a78bfa);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .hero p {
      color: var(--muted);
      font-size: 0.98rem;
      margin-bottom: 28px;
    }

    /* Arama ve Kalite Barı */
    .command-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 10px;
      backdrop-filter: blur(16px);
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
      margin-bottom: 18px;
    }

    .input-wrap {
      flex: 1;
      min-width: 240px;
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 0 12px;
    }

    .input-wrap i { color: var(--cyan); }

    .input-wrap input {
      width: 100%;
      background: transparent;
      border: none;
      outline: none;
      color: var(--text);
      font-size: 0.96rem;
      padding: 10px 0;
    }

    .quality-select {
      background: rgba(255, 255, 255, 0.05);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 0 14px;
      height: 44px;
      font-size: 0.85rem;
      font-weight: 600;
      outline: none;
      cursor: pointer;
    }

    .btn-search {
      background: linear-gradient(135deg, var(--cyan), var(--violet));
      color: white;
      border: none;
      border-radius: 12px;
      padding: 0 22px;
      height: 44px;
      font-weight: 700;
      font-size: 0.9rem;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      transition: transform 0.18s, filter 0.18s;
    }

    .btn-search:hover { transform: translateY(-1px); filter: brightness(1.08); }

    /* Hızlı Etiketler */
    .tags {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 8px;
    }

    .tag {
      font-size: 0.78rem;
      padding: 6px 12px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.04);
      border: 1px solid var(--border);
      color: #cbd5e1;
      cursor: pointer;
      transition: 0.2s;
    }

    .tag:hover {
      border-color: rgba(6, 182, 212, 0.5);
      background: rgba(6, 182, 212, 0.12);
      color: #e0f2fe;
    }

    /* Sonuç Kartları */
    .grid {
      max-width: 1180px;
      margin: 0 auto 100px;
      padding: 0 20px;
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(295px, 1fr));
      gap: 20px;
    }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      transition: transform 0.22s, border-color 0.22s, box-shadow 0.22s;
      animation: rise 0.35s ease both;
    }

    @keyframes rise {
      from { opacity: 0; transform: translateY(14px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .card:hover {
      transform: translateY(-4px);
      border-color: rgba(139, 92, 246, 0.45);
      box-shadow: 0 20px 45px rgba(0, 0, 0, 0.5);
    }

    .thumb {
      position: relative;
      aspect-ratio: 16 / 9;
      background: #0b0e14;
      overflow: hidden;
    }

    .thumb img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      transition: transform 0.35s;
    }

    .card:hover .thumb img { transform: scale(1.04); }

    .time-pill {
      position: absolute;
      bottom: 8px;
      right: 8px;
      background: rgba(7, 9, 14, 0.86);
      padding: 3px 8px;
      border-radius: 6px;
      font-size: 0.74rem;
      font-weight: 700;
      border: 1px solid rgba(255,255,255,0.1);
    }

    .card-body {
      padding: 15px;
      display: flex;
      flex-direction: column;
      flex: 1;
    }

    .card-title {
      font-size: 0.94rem;
      font-weight: 700;
      line-height: 1.38;
      margin-bottom: 6px;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }

    .card-meta {
      font-size: 0.78rem;
      color: var(--muted);
      display: flex;
      gap: 10px;
      margin-bottom: 14px;
    }

    .card-actions {
      margin-top: auto;
      display: grid;
      grid-template-columns: 1fr 1fr 38px;
      gap: 8px;
    }

    .act-btn {
      border: none;
      border-radius: 10px;
      padding: 9px 10px;
      font-size: 0.8rem;
      font-weight: 700;
      color: white;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: 0.18s;
    }

    .act-mp3 { background: linear-gradient(135deg, #10b981, #059669); }
    .act-mp4 { background: linear-gradient(135deg, #6366f1, #8b5cf6); }
    .act-link {
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid var(--border);
      color: #cbd5e1;
      border-radius: 10px;
      cursor: pointer;
    }

    .act-btn:hover, .act-link:hover { filter: brightness(1.12); transform: translateY(-1px); }

    .empty-state {
      grid-column: 1 / -1;
      text-align: center;
      padding: 48px 20px;
      color: var(--muted);
    }

    .empty-state i { font-size: 2.2rem; color: var(--cyan); margin-bottom: 12px; }

    /* Sağ Alt Kuyruk */
    .drawer {
      position: fixed;
      right: 18px;
      bottom: 18px;
      width: 320px;
      max-width: calc(100vw - 36px);
      background: rgba(12, 16, 24, 0.94);
      border: 1px solid var(--border);
      border-radius: 14px;
      backdrop-filter: blur(16px);
      box-shadow: 0 22px 55px rgba(0,0,0,0.6);
      overflow: hidden;
      z-index: 50;
    }

    .drawer-head {
      padding: 11px 14px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: rgba(255, 255, 255, 0.03);
      font-size: 0.85rem;
      font-weight: 700;
      cursor: pointer;
    }

    .drawer-body {
      max-height: 210px;
      overflow-y: auto;
      padding: 10px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .q-item {
      padding: 9px 10px;
      border-radius: 10px;
      background: rgba(255, 255, 255, 0.04);
      border: 1px solid var(--border);
      font-size: 0.78rem;
    }

    .q-top { display: flex; justify-content: space-between; gap: 8px; font-weight: 600; margin-bottom: 3px; }
    .st-ok { color: #34d399; }
    .st-warn { color: #fbbf24; }
    .st-err { color: #fb7185; }

    .toast {
      position: fixed;
      left: 50%;
      bottom: 24px;
      transform: translateX(-50%) translateY(90px);
      background: var(--surface-solid);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 11px 18px;
      border-radius: 12px;
      font-size: 0.84rem;
      box-shadow: 0 14px 35px rgba(0,0,0,0.5);
      transition: transform 0.25s;
      z-index: 100;
    }
    .toast.show { transform: translateX(-50%) translateY(0); }
  </style>
</head>
<body>

  <nav class="navbar">
    <div class="logo">
      <div class="logo-mark"><i class="fa-solid fa-wave-square"></i></div>
      <span>ALORA <span style="color:var(--cyan);">STUDIO</span></span>
    </div>
    <div class="nav-right">
      <span class="badge live"><i class="fa-solid fa-circle"></i> Canlı Arama</span>
      <button class="badge" style="cursor:pointer;" onclick="clearQueue()"><i class="fa-solid fa-broom"></i> Temizle</button>
    </div>
  </nav>

  <section class="hero">
    <h1>Müziği Keşfet, <span>Anında Yönet.</span></h1>
    <p>Alora Studio ile gerçek YouTube araması yap, formatını seç ve kuyruğundan takip et.</p>

    <form class="command-bar" id="searchForm">
      <div class="input-wrap">
        <i class="fa-solid fa-magnifying-glass"></i>
        <input type="text" id="searchInput" placeholder="Şarkı adı, sanatçı veya doğrudan .mp3/.mp4 linki..." required />
      </div>

      <select class="quality-select" id="audioQuality">
        <option value="MP3 320" selected>MP3 320 kbps</option>
        <option value="MP3 192">MP3 192 kbps</option>
        <option value="FLAC">FLAC</option>
      </select>

      <select class="quality-select" id="videoQuality">
        <option value="1080p" selected>1080p MP4</option>
        <option value="720p">720p MP4</option>
        <option value="4K">4K MP4</option>
      </select>

      <button type="submit" class="btn-search">
        Ara <i class="fa-solid fa-arrow-right"></i>
      </button>
    </form>

    <div class="tags">
      <span class="tag" onclick="quickSearch('BLOK3 - Sevmedim Seni')">BLOK3 - Sevmedim Seni</span>
      <span class="tag" onclick="quickSearch('Lvbel C5 - Sezen Aksu')">Lvbel C5 - Sezen Aksu</span>
      <span class="tag" onclick="quickSearch('Motive - Ölümsüz')">Motive - Ölümsüz</span>
      <span class="tag" onclick="quickSearch('Gazapizm - Unutulacak Dünler')">Gazapizm - Unutulacak Dünler</span>
      <span class="tag" onclick="quickSearch('The Weeknd - Blinding Lights')">The Weeknd - Blinding Lights</span>
    </div>
  </section>

  <main class="grid" id="resultsGrid">
    <div class="empty-state">
      <i class="fa-solid fa-compact-disc"></i>
      <p>Yukarıdaki kutudan bir şarkı arat veya doğrudan bir medya bağlantısı gir.</p>
    </div>
  </main>

  <aside class="drawer">
    <div class="drawer-head" onclick="toggleDrawer()">
      <span><i class="fa-solid fa-list-check"></i> Kuyruk (<span id="qCount">0</span>)</span>
      <i class="fa-solid fa-chevron-down" id="qIcon"></i>
    </div>
    <div class="drawer-body" id="qBody">
      <div style="color:#8b95a5; font-size:0.78rem; text-align:center; padding:8px;">Kuyruk şu an boş.</div>
    </div>
  </aside>

  <div class="toast" id="toast"></div>

  <script>
    let queue = [];
    let drawerOpen = true;

    function showToast(msg) {
      const el = document.getElementById('toast');
      el.textContent = msg;
      el.classList.add('show');
      setTimeout(() => el.classList.remove('show'), 3200);
    }

    function toggleDrawer() {
      drawerOpen = !drawerOpen;
      document.getElementById('qBody').style.display = drawerOpen ? 'flex' : 'none';
      document.getElementById('qIcon').className = drawerOpen ? 'fa-solid fa-chevron-down' : 'fa-solid fa-chevron-up';
    }

    function clearQueue() {
      queue = [];
      renderQueue();
      showToast('Kuyruk temizlendi.');
    }

    function renderQueue() {
      document.getElementById('qCount').textContent = queue.length;
      const body = document.getElementById('qBody');
      if (!queue.length) {
        body.innerHTML = '<div style="color:#8b95a5; font-size:0.78rem; text-align:center; padding:8px;">Kuyruk şu an boş.</div>';
        return;
      }
      body.innerHTML = queue.map(item => `
        <div class="q-item">
          <div class="q-top">
            <span style="white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${item.title}</span>
            <span class="${item.cls}">${item.status}</span>
          </div>
          <div style="color:#8b95a5; font-size:0.73rem;">${item.detail}</div>
        </div>
      `).join('');
    }

    function startDirectDownload(title, fmt, url) {
      const isDirect = /\\.(mp3|mp4|wav|m4a|ogg)(\\?.*)?$/i.test(url);
      if (isDirect) {
        queue.unshift({ title, detail: fmt + ' indiriliyor...', status: 'Başladı', cls: 'st-ok' });
        renderQueue();
        const a = document.createElement('a');
        a.href = `/download?url=${encodeURIComponent(url)}&format=${fmt.toLowerCase().includes('mp4') ? 'mp4' : 'mp3'}`;
        a.download = '';
        document.body.appendChild(a);
        a.click();
        a.remove();
        showToast('İndirme başlatıldı: ' + title);
      } else {
        queue.unshift({
          title,
          detail: 'YouTube bağlantıları doğrudan indirilemez.',
          status: 'Uyarı',
          cls: 'st-warn'
        });
        renderQueue();
        showToast('Bu kaynak doğrudan dosya linki değil. Sağdaki ikonla YouTube’da açabilirsin.');
      }
    }

    function quickSearch(q) {
      document.getElementById('searchInput').value = q;
      doSearch(q);
    }

    document.getElementById('searchForm').addEventListener('submit', (e) => {
      e.preventDefault();
      const val = document.getElementById('searchInput').value.trim();
      if (!val) return;
      if (val.startsWith('http://') || val.startsWith('https://')) {
        const fmt = val.toLowerCase().includes('.mp4') ? 'MP4' : 'MP3';
        startDirectDownload('Doğrudan Bağlantı', fmt, val);
      } else {
        doSearch(val);
      }
    });

    async function doSearch(query) {
      const grid = document.getElementById('resultsGrid');
      grid.innerHTML = `
        <div class="empty-state">
          <i class="fa-solid fa-spinner fa-spin"></i>
          <p>"${escapeHtml(query)}" aranıyor...</p>
        </div>
      `;

      try {
        const res = await fetch('/api/search?q=' + encodeURIComponent(query));
        const data = await res.json();

        if (!res.ok || !data.results || !data.results.length) {
          grid.innerHTML = `<div class="empty-state"><i class="fa-solid fa-circle-exclamation"></i><p>${data.error || 'Sonuç bulunamadı.'}</p></div>`;
          return;
        }

        const audioFmt = document.getElementById('audioQuality').value;
        const videoFmt = document.getElementById('videoQuality').value;

        grid.innerHTML = data.results.map(v => `
          <article class="card">
            <div class="thumb">
              <img src="${v.thumbnail}" alt="${escapeHtml(v.title)}" loading="lazy" />
              <span class="time-pill">${v.duration}</span>
            </div>
            <div class="card-body">
              <h3 class="card-title">${escapeHtml(v.title)}</h3>
              <div class="card-meta">
                <span><i class="fa-solid fa-microphone-lines"></i> ${escapeHtml(v.channel)}</span>
                <span><i class="fa-solid fa-eye"></i> ${v.views}</span>
              </div>
              <div class="card-actions">
                <button class="act-btn act-mp3" onclick="startDirectDownload('${escapeAttr(v.title)}', '${audioFmt}', '${v.url}')">
                  <i class="fa-solid fa-music"></i> ${audioFmt}
                </button>
                <button class="act-btn act-mp4" onclick="startDirectDownload('${escapeAttr(v.title)}', '${videoFmt}', '${v.url}')">
                  <i class="fa-solid fa-film"></i> ${videoFmt}
                </button>
                <button class="act-link" title="YouTube'da Aç" onclick="window.open('${v.url}', '_blank')">
                  <i class="fa-solid fa-arrow-up-right-from-square"></i>
                </button>
              </div>
            </div>
          </article>
        `).join('');
      } catch (err) {
        grid.innerHTML = `<div class="empty-state"><i class="fa-solid fa-triangle-exclamation"></i><p>Bağlantı hatası oluştu.</p></div>`;
      }
    }

    function escapeHtml(s) {
      return String(s).replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
    }
    function escapeAttr(s) {
      return String(s).replace(/['"]/g, '');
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
        filename = f"alora_studio.{fmt}"
        return Response(
            r.iter_content(chunk_size=8192),
            content_type=content_type,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )
    except Exception as e:
        return jsonify({"error": f"İndirme başarısız: {e}"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
