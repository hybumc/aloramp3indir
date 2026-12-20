from flask import Flask, request, jsonify, render_template_string
import yt_dlp

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Alora Studio | Müzik & Video Oynatıcı</title>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" />
  <style>
    :root {
      --bg: #f8fafc;
      --surface: rgba(255, 255, 255, 0.92);
      --border: #e2e8f0;
      --text: #0f172a;
      --muted: #64748b;
      --teal: #0d9488;
      --teal-dark: #0f766e;
      --cyan: #06b6d4;
      --purple: #9333ea;
      --pink: #db2777;
      --emerald: #10b981;
      --blue: #2563eb;
      --shadow: 0 12px 32px -12px rgba(15, 23, 42, 0.1);
      --shadow-hover: 0 22px 44px -14px rgba(15, 23, 42, 0.18);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
    }

    html { scroll-behavior: smooth; }

    body {
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
      overflow-x: hidden;
      position: relative;
    }

    /* Hareketli Arka Plan Işık Küreleri */
    .bg-orb {
      position: fixed;
      border-radius: 50%;
      filter: blur(80px);
      opacity: 0.35;
      z-index: -1;
      pointer-events: none;
      animation: floatOrb 12s ease-in-out infinite alternate;
    }
    .orb-1 { width: 420px; height: 420px; background: #99f6e4; top: -120px; left: -100px; }
    .orb-2 { width: 380px; height: 380px; background: #e9d5ff; top: 80px; right: -100px; animation-delay: -4s; }
    .orb-3 { width: 340px; height: 340px; background: #fbcfe8; bottom: -100px; left: 30%; animation-delay: -8s; }

    @keyframes floatOrb {
      0% { transform: translate(0, 0) scale(1); }
      100% { transform: translate(35px, 28px) scale(1.08); }
    }

    @keyframes fadeSlideUp {
      from { opacity: 0; transform: translateY(22px); }
      to { opacity: 1; transform: translateY(0); }
    }

    @keyframes pulseGlow {
      0%, 100% { box-shadow: 0 0 0 0 rgba(13, 148, 136, 0.35); }
      50% { box-shadow: 0 0 0 10px rgba(13, 148, 136, 0); }
    }

    @keyframes gradientMove {
      0% { background-position: 0% 50%; }
      50% { background-position: 100% 50%; }
      100% { background-position: 0% 50%; }
    }

    /* Üst Navigasyon */
    .navbar {
      background: rgba(255, 255, 255, 0.82);
      backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
      position: sticky;
      top: 0;
      z-index: 40;
      animation: fadeSlideUp 0.5s ease both;
    }

    .nav-inner {
      max-width: 1180px;
      margin: 0 auto;
      padding: 14px 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      font-weight: 800;
      font-size: 1.2rem;
      letter-spacing: 0.4px;
      text-decoration: none;
      color: var(--text);
    }

    .brand-icon {
      width: 32px;
      height: 32px;
      border-radius: 50%;
      background: linear-gradient(135deg, var(--teal), var(--purple));
      color: #fff;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 0.85rem;
      animation: pulseGlow 2.8s infinite;
    }

    .nav-links {
      display: flex;
      align-items: center;
      gap: 22px;
      font-size: 0.88rem;
      font-weight: 600;
    }

    .nav-links a {
      text-decoration: none;
      color: var(--muted);
      transition: color 0.2s, transform 0.2s;
    }

    .nav-links a:hover { color: var(--teal); transform: translateY(-1px); }

    .nav-btn {
      background: #fff;
      border: 1px solid var(--border);
      color: var(--teal);
      padding: 8px 14px;
      border-radius: 10px;
      font-size: 0.84rem;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: all 0.22s;
    }

    .nav-btn:hover {
      border-color: var(--teal);
      background: #f0fdfa;
      transform: translateY(-2px);
    }

    /* Hero */
    .hero {
      max-width: 920px;
      margin: 54px auto 34px;
      padding: 0 20px;
      text-align: center;
      animation: fadeSlideUp 0.65s ease both;
    }

    .hero-badge {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      padding: 6px 15px;
      border-radius: 999px;
      background: rgba(240, 253, 250, 0.9);
      border: 1px solid #99f6e4;
      color: var(--teal);
      font-size: 0.78rem;
      font-weight: 700;
      margin-bottom: 18px;
    }

    .hero-title {
      font-size: clamp(2.8rem, 6.5vw, 4.6rem);
      font-weight: 900;
      letter-spacing: -1.8px;
      line-height: 1.05;
      margin-bottom: 14px;
      background: linear-gradient(90deg, var(--teal), var(--cyan), var(--purple), var(--pink), var(--teal));
      background-size: 300% auto;
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      animation: gradientMove 6s linear infinite;
    }

    .hero-subtitle {
      color: var(--muted);
      font-size: 1.05rem;
      max-width: 600px;
      margin: 0 auto 28px;
      line-height: 1.55;
    }

    /* Arama Kartı */
    .search-card {
      background: var(--surface);
      backdrop-filter: blur(12px);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 10px;
      box-shadow: var(--shadow);
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      max-width: 760px;
      margin: 0 auto 18px;
      transition: box-shadow 0.25s, border-color 0.25s;
    }

    .search-card:focus-within {
      border-color: var(--teal);
      box-shadow: 0 18px 40px -12px rgba(13, 148, 136, 0.22);
    }

    .search-input-wrap {
      flex: 1;
      min-width: 220px;
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 0 14px;
    }

    .search-input-wrap i { color: var(--teal); }

    .search-input-wrap input {
      width: 100%;
      border: none;
      outline: none;
      background: transparent;
      font-size: 0.96rem;
      color: var(--text);
      padding: 10px 0;
    }

    .btn-primary {
      background: linear-gradient(135deg, var(--teal), var(--cyan));
      color: #fff;
      border: none;
      border-radius: 11px;
      padding: 0 26px;
      height: 44px;
      font-size: 0.9rem;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      transition: transform 0.2s, box-shadow 0.2s, filter 0.2s;
    }

    .btn-primary:hover {
      transform: translateY(-2px);
      box-shadow: 0 10px 22px -6px rgba(13, 148, 136, 0.45);
      filter: brightness(1.05);
    }

    .chips {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 8px;
      margin-top: 12px;
    }

    .chip {
      background: rgba(255, 255, 255, 0.9);
      border: 1px solid var(--border);
      color: var(--muted);
      padding: 6px 14px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.22s;
    }

    .chip:hover {
      border-color: var(--teal);
      color: var(--teal);
      background: #f0fdfa;
      transform: translateY(-2px);
    }

    /* Platform Göstergeleri */
    .section {
      max-width: 1180px;
      margin: 0 auto;
      padding: 30px 20px;
    }

    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 14px;
    }

    .stat-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 20px 14px;
      text-align: center;
      box-shadow: var(--shadow);
      transition: transform 0.25s, box-shadow 0.25s;
    }
    .stat-card:hover { transform: translateY(-4px); box-shadow: var(--shadow-hover); }

    .stat-icon {
      width: 36px;
      height: 36px;
      border-radius: 11px;
      margin: 0 auto 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 1rem;
    }

    .ic-teal { background: #f0fdfa; color: var(--teal); }
    .ic-blue { background: #eff6ff; color: var(--blue); }
    .ic-purple { background: #faf5ff; color: var(--purple); }
    .ic-pink { background: #fdf2f8; color: var(--pink); }

    .stat-value { font-size: 1.5rem; font-weight: 800; color: var(--text); margin-bottom: 2px; }
    .stat-label { font-size: 0.72rem; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; }

    /* Arama Sonuçları */
    .results-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(295px, 1fr));
      gap: 20px;
    }

    .media-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 18px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      box-shadow: var(--shadow);
      transition: transform 0.28s, box-shadow 0.28s, border-color 0.28s;
      animation: fadeSlideUp 0.45s ease both;
      cursor: pointer;
    }

    .media-card:hover {
      transform: translateY(-6px);
      box-shadow: var(--shadow-hover);
      border-color: #99f6e4;
    }

    .thumb {
      position: relative;
      aspect-ratio: 16 / 9;
      background: #e2e8f0;
      overflow: hidden;
    }

    .thumb img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      transition: transform 0.4s ease;
    }

    .media-card:hover .thumb img { transform: scale(1.06); }

    .play-overlay {
      position: absolute;
      inset: 0;
      background: rgba(15, 23, 42, 0.28);
      display: flex;
      align-items: center;
      justify-content: center;
      opacity: 0;
      transition: opacity 0.25s;
    }

    .media-card:hover .play-overlay { opacity: 1; }

    .play-circle {
      width: 54px;
      height: 54px;
      border-radius: 50%;
      background: linear-gradient(135deg, var(--teal), var(--cyan));
      color: #fff;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 1.2rem;
      box-shadow: 0 10px 25px rgba(13, 148, 136, 0.5);
      transform: scale(0.88);
      transition: transform 0.25s;
    }

    .media-card:hover .play-circle { transform: scale(1); }

    .duration {
      position: absolute;
      right: 10px;
      bottom: 10px;
      background: rgba(15, 23, 42, 0.86);
      color: #fff;
      padding: 3px 8px;
      border-radius: 7px;
      font-size: 0.72rem;
      font-weight: 700;
    }

    .media-body {
      padding: 15px;
      display: flex;
      flex-direction: column;
      flex: 1;
    }

    .media-title {
      font-size: 0.94rem;
      font-weight: 700;
      line-height: 1.38;
      margin-bottom: 6px;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }

    .media-meta {
      font-size: 0.78rem;
      color: var(--muted);
      display: flex;
      gap: 12px;
      margin-bottom: 14px;
    }

    .play-btn {
      margin-top: auto;
      width: 100%;
      border: none;
      border-radius: 11px;
      padding: 10px 14px;
      font-size: 0.85rem;
      font-weight: 700;
      color: #fff;
      background: linear-gradient(135deg, var(--teal), var(--cyan));
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      transition: transform 0.18s, filter 0.18s;
    }
    .play-btn:hover { transform: translateY(-1px); filter: brightness(1.06); }

    .state-box {
      grid-column: 1 / -1;
      text-align: center;
      padding: 46px 20px;
      background: var(--surface);
      border: 1px dashed var(--border);
      border-radius: 18px;
      color: var(--muted);
    }

    .state-box i { font-size: 2.1rem; color: var(--teal); margin-bottom: 10px; }

    /* Site İçi Oynatıcı Modalı */
    .player-modal {
      position: fixed;
      inset: 0;
      background: rgba(15, 23, 42, 0.72);
      backdrop-filter: blur(8px);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
      z-index: 100;
      animation: fadeSlideUp 0.25s ease both;
    }

    .player-modal.open { display: flex; }

    .player-box {
      width: 100%;
      max-width: 900px;
      background: #0f172a;
      border-radius: 20px;
      overflow: hidden;
      box-shadow: 0 30px 70px rgba(0, 0, 0, 0.45);
      border: 1px solid rgba(255,255,255,0.12);
    }

    .player-frame-wrap {
      position: relative;
      aspect-ratio: 16 / 9;
      background: #000;
    }

    .player-frame-wrap iframe {
      width: 100%;
      height: 100%;
      border: none;
    }

    .player-bar {
      padding: 14px 18px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      color: #fff;
      background: #0f172a;
    }

    .player-info {
      min-width: 200px;
      flex: 1;
    }

    .player-title {
      font-size: 0.96rem;
      font-weight: 700;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .player-channel {
      font-size: 0.78rem;
      color: #94a3b8;
      margin-top: 2px;
    }

    .player-controls {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .ctrl-btn {
      background: rgba(255,255,255,0.1);
      color: #fff;
      border: 1px solid rgba(255,255,255,0.14);
      border-radius: 10px;
      padding: 8px 12px;
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: 0.2s;
    }

    .ctrl-btn:hover { background: var(--teal); border-color: var(--teal); }
    .ctrl-close:hover { background: #e11d48; border-color: #e11d48; }

    /* Footer */
    footer {
      margin-top: 40px;
      border-top: 1px solid var(--border);
      background: rgba(255,255,255,0.85);
      padding: 32px 24px;
    }

    .footer-inner {
      max-width: 1180px;
      margin: 0 auto;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      font-size: 0.84rem;
      color: var(--muted);
    }

    @media (max-width: 680px) {
      .nav-links { display: none; }
    }
  </style>
</head>
<body>

  <div class="bg-orb orb-1"></div>
  <div class="bg-orb orb-2"></div>
  <div class="bg-orb orb-3"></div>

  <nav class="navbar">
    <div class="nav-inner">
      <a href="#" class="brand">
        <span class="brand-icon"><i class="fa-solid fa-wave-square"></i></span>
        <span>ALORA</span>
      </a>
      <div class="nav-links">
        <a href="#results">Keşfet</a>
      </div>
      <button class="nav-btn" onclick="openLastPlayed()">
        <i class="fa-solid fa-play"></i> Oynatıcıyı Aç
      </button>
    </div>
  </nav>

  <section class="hero">
    <div class="hero-badge"><i class="fa-solid fa-bolt"></i> Alora Kesintisiz Oynatıcı</div>
    <h1 class="hero-title">ALORA</h1>
    <p class="hero-subtitle">Başka bir siteye gitmeden şarkı ve videoları doğrudan burada arayıp oynatın.</p>

    <form class="search-card" id="searchForm">
      <div class="search-input-wrap">
        <i class="fa-solid fa-magnifying-glass"></i>
        <input type="text" id="searchInput" placeholder="Şarkı adı veya sanatçı yaz..." required />
      </div>
      <button type="submit" class="btn-primary">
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

  <!-- Göstergeler -->
  <section class="section">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon ic-teal"><i class="fa-solid fa-magnifying-glass"></i></div>
        <div class="stat-value" id="statSearches">0</div>
        <div class="stat-label">Arama</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon ic-blue"><i class="fa-solid fa-photo-film"></i></div>
        <div class="stat-value" id="statResults">0</div>
        <div class="stat-label">Sonuç</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon ic-purple"><i class="fa-solid fa-circle-play"></i></div>
        <div class="stat-value" id="statPlays">0</div>
        <div class="stat-label">Oynatılan</div>
      </div>
    </div>
  </section>

  <!-- Arama Sonuçları -->
  <section class="section" id="results">
    <div class="results-grid" id="resultsGrid">
      <div class="state-box">
        <i class="fa-solid fa-headphones"></i>
        <p>Yukarıdaki arama kutusundan bir şarkı veya sanatçı aratarak doğrudan burada dinleyin.</p>
      </div>
    </div>
  </section>

  <footer>
    <div class="footer-inner">
      <div class="brand" style="font-size:1rem;">
        <span class="brand-icon" style="width:24px;height:24px;font-size:0.7rem;"><i class="fa-solid fa-wave-square"></i></span>
        <span>ALORA Studio</span>
      </div>
      <div>© 2026 Alora Medya Platformu</div>
    </div>
  </footer>

  <!-- Site İçi Oynatıcı Modalı -->
  <div class="player-modal" id="playerModal" onclick="if(event.target === this) closePlayer()">
    <div class="player-box">
      <div class="player-frame-wrap">
        <iframe id="playerIframe" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
      </div>
      <div class="player-bar">
        <div class="player-info">
          <div class="player-title" id="playerTitle">—</div>
          <div class="player-channel" id="playerChannel">—</div>
        </div>
        <div class="player-controls">
          <button class="ctrl-btn" onclick="prevTrack()"><i class="fa-solid fa-backward-step"></i> Önceki</button>
          <button class="ctrl-btn" onclick="nextTrack()">Sonraki <i class="fa-solid fa-forward-step"></i></button>
          <button class="ctrl-btn ctrl-close" onclick="closePlayer()"><i class="fa-solid fa-xmark"></i> Kapat</button>
        </div>
      </div>
    </div>
  </div>

  <script>
    let currentList = [];
    let currentIndex = -1;
    let searchCount = 0;
    let playCount = 0;

    function updateStats(resultCount) {
      document.getElementById('statSearches').textContent = searchCount;
      if (typeof resultCount === 'number') {
        document.getElementById('statResults').textContent = resultCount;
      }
      document.getElementById('statPlays').textContent = playCount;
    }

    function openPlayerByIndex(idx) {
      if (!currentList.length || idx < 0 || idx >= currentList.length) return;
      currentIndex = idx;
      const item = currentList[idx];
      document.getElementById('playerIframe').src =
        `https://www.youtube.com/embed/${encodeURIComponent(item.id)}?autoplay=1&rel=0&modestbranding=1`;
      document.getElementById('playerTitle').textContent = item.title;
      document.getElementById('playerChannel').textContent = item.channel;
      document.getElementById('playerModal').classList.add('open');
      playCount += 1;
      updateStats();
    }

    function openLastPlayed() {
      if (currentIndex >= 0) {
        document.getElementById('playerModal').classList.add('open');
      } else if (currentList.length > 0) {
        openPlayerByIndex(0);
      }
    }

    function prevTrack() {
      if (!currentList.length) return;
      const prev = (currentIndex - 1 + currentList.length) % currentList.length;
      openPlayerByIndex(prev);
    }

    function nextTrack() {
      if (!currentList.length) return;
      const next = (currentIndex + 1) % currentList.length;
      openPlayerByIndex(next);
    }

    function closePlayer() {
      document.getElementById('playerModal').classList.remove('open');
      document.getElementById('playerIframe').src = '';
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
      grid.innerHTML = `<div class="state-box"><i class="fa-solid fa-spinner fa-spin"></i><p>"${escapeHtml(query)}" aranıyor...</p></div>`;
      document.getElementById('results').scrollIntoView({ behavior: 'smooth', block: 'start' });

      try {
        const res = await fetch('/api/search?q=' + encodeURIComponent(query));
        const data = await res.json();

        searchCount += 1;
        if (!res.ok || !data.results || !data.results.length) {
          currentList = [];
          updateStats(0);
          grid.innerHTML = `<div class="state-box"><i class="fa-solid fa-circle-exclamation"></i><p>${data.error || 'Sonuç bulunamadı.'}</p></div>`;
          return;
        }

        currentList = data.results;
        updateStats(data.results.length);
        grid.innerHTML = data.results.map((v, idx) => `
          <article class="media-card" style="animation-delay:${idx * 0.05}s" onclick="openPlayerByIndex(${idx})">
            <div class="thumb">
              <img src="${v.thumbnail}" alt="${escapeHtml(v.title)}" loading="lazy" />
              <div class="play-overlay">
                <div class="play-circle"><i class="fa-solid fa-play"></i></div>
              </div>
              <span class="duration">${v.duration}</span>
            </div>
            <div class="media-body">
              <h3 class="media-title">${escapeHtml(v.title)}</h3>
              <div class="media-meta">
                <span><i class="fa-solid fa-user"></i> ${escapeHtml(v.channel)}</span>
                <span><i class="fa-solid fa-eye"></i> ${v.views}</span>
              </div>
              <button class="play-btn" type="button" onclick="event.stopPropagation(); openPlayerByIndex(${idx})">
                <i class="fa-solid fa-play"></i> Burada Oynat
              </button>
            </div>
          </article>
        `).join('');
      } catch (err) {
        grid.innerHTML = `<div class="state-box"><i class="fa-solid fa-triangle-exclamation"></i><p>Bağlantı hatası oluştu.</p></div>`;
      }
    }

    function escapeHtml(s) {
      return String(s).replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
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
            info = ydl.extract_info(f"ytsearch12:{query}", download=False)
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

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
