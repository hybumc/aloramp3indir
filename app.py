from flask import Flask, request, jsonify, send_file, render_template_string, after_this_request
import yt_dlp
import os
import shutil
import tempfile

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Alora Studio | Medya & Ses Platformu</title>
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
      --rose: #e11d48;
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
      box-shadow: 0 8px 18px -6px rgba(13, 148, 136, 0.25);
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
      transition: transform 0.2s;
    }
    .hero-badge:hover { transform: scale(1.04); }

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
      max-width: 840px;
      margin: 0 auto 18px;
      transition: box-shadow 0.25s, border-color 0.25s;
    }

    .search-card:focus-within {
      border-color: var(--teal);
      box-shadow: 0 18px 40px -12px rgba(13, 148, 136, 0.22);
    }

    .search-input-wrap {
      flex: 1;
      min-width: 240px;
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

    .select-box {
      background: #f8fafc;
      border: 1px solid var(--border);
      color: var(--text);
      border-radius: 11px;
      padding: 0 12px;
      height: 44px;
      font-size: 0.85rem;
      font-weight: 600;
      outline: none;
      cursor: pointer;
      transition: border-color 0.2s;
    }
    .select-box:hover { border-color: var(--teal); }

    .btn-primary {
      background: linear-gradient(135deg, var(--teal), var(--cyan));
      color: #fff;
      border: none;
      border-radius: 11px;
      padding: 0 24px;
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
      padding: 34px 20px;
    }

    .section-eyebrow {
      text-align: center;
      font-size: 0.74rem;
      font-weight: 700;
      letter-spacing: 1.5px;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 18px;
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
      transition: transform 0.25s, box-shadow 0.25s, border-color 0.25s;
      animation: fadeSlideUp 0.7s ease both;
    }

    .stat-card:hover {
      transform: translateY(-4px);
      box-shadow: var(--shadow-hover);
      border-color: #cbd5e1;
    }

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

    .stat-value {
      font-size: 1.5rem;
      font-weight: 800;
      color: var(--text);
      margin-bottom: 2px;
    }

    .stat-label {
      font-size: 0.72rem;
      font-weight: 700;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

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

    .media-actions {
      margin-top: auto;
      display: grid;
      grid-template-columns: 1fr 1fr 40px;
      gap: 8px;
    }

    .dl-btn {
      border: none;
      border-radius: 10px;
      padding: 9px 10px;
      font-size: 0.82rem;
      font-weight: 700;
      color: #fff;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: transform 0.18s, filter 0.18s;
    }

    .dl-mp3 { background: linear-gradient(135deg, #10b981, #059669); }
    .dl-mp4 { background: linear-gradient(135deg, #3b82f6, #2563eb); }
    .dl-yt {
      background: #f8fafc;
      border: 1px solid var(--border);
      color: #e11d48;
      border-radius: 10px;
      cursor: pointer;
      transition: 0.2s;
    }
    .dl-yt:hover { background: #fff1f2; border-color: #fda4af; }
    .dl-btn:hover { transform: translateY(-1px); filter: brightness(1.06); }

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

    /* Neler Yapabilirsiniz */
    .section-head {
      text-align: center;
      margin-bottom: 26px;
    }

    .section-head h2 {
      font-size: 1.8rem;
      font-weight: 800;
      margin-bottom: 6px;
    }

    .section-head p { color: var(--muted); font-size: 0.94rem; }

    .features-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 16px;
    }

    .feature-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 24px;
      box-shadow: var(--shadow);
      transition: transform 0.25s, box-shadow 0.25s;
    }

    .feature-card:hover { transform: translateY(-4px); box-shadow: var(--shadow-hover); }

    .feature-card h3 {
      font-size: 1.04rem;
      font-weight: 700;
      margin: 12px 0 6px;
    }

    .feature-card p {
      font-size: 0.86rem;
      color: var(--muted);
      line-height: 1.5;
    }

    /* Footer */
    footer {
      margin-top: 40px;
      border-top: 1px solid var(--border);
      background: rgba(255,255,255,0.85);
      padding: 34px 24px;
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

    /* Sağ Alt Kuyruk */
    .queue {
      position: fixed;
      right: 18px;
      bottom: 18px;
      width: 330px;
      max-width: calc(100vw - 36px);
      background: rgba(255,255,255,0.96);
      backdrop-filter: blur(14px);
      border: 1px solid var(--border);
      border-radius: 16px;
      box-shadow: 0 22px 50px rgba(15, 23, 42, 0.18);
      overflow: hidden;
      z-index: 50;
      animation: fadeSlideUp 0.6s ease both;
    }

    .queue-head {
      padding: 12px 15px;
      font-size: 0.84rem;
      font-weight: 700;
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: #f8fafc;
      border-bottom: 1px solid var(--border);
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

    .q-row {
      padding: 9px 10px;
      border-radius: 10px;
      background: #f8fafc;
      border: 1px solid var(--border);
      font-size: 0.78rem;
      animation: fadeSlideUp 0.25s ease both;
    }

    .q-top { display: flex; justify-content: space-between; gap: 8px; font-weight: 700; margin-bottom: 2px; }
    .ok { color: var(--emerald); }
    .wait { color: #d97706; }
    .err { color: var(--rose); }

    .toast {
      position: fixed;
      left: 50%;
      bottom: 22px;
      transform: translateX(-50%) translateY(90px);
      background: var(--text);
      color: #fff;
      padding: 11px 18px;
      border-radius: 12px;
      font-size: 0.84rem;
      max-width: 90vw;
      box-shadow: 0 12px 30px rgba(15, 23, 42, 0.25);
      transition: transform 0.25s cubic-bezier(.22,1,.36,1);
      z-index: 100;
    }
    .toast.show { transform: translateX(-50%) translateY(0); }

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
        <a href="#features">Özellikler</a>
      </div>
      <button class="nav-btn" onclick="clearQueue()">
        <i class="fa-solid fa-trash-can"></i> Kuyruğu Temizle
      </button>
    </div>
  </nav>

  <section class="hero">
    <div class="hero-badge"><i class="fa-solid fa-bolt"></i> Alora Medya Platformu</div>
    <h1 class="hero-title">ALORA</h1>
    <p class="hero-subtitle">YouTube üzerinde anlık arama yapın, MP3 veya MP4 formatını seçip kuyruktan takip edin.</p>

    <form class="search-card" id="searchForm">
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

  <!-- Gerçek Zamanlı Göstergeler -->
  <section class="section">
    <div class="section-eyebrow">Oturum Göstergeleri</div>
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
        <div class="stat-icon ic-purple"><i class="fa-solid fa-list-check"></i></div>
        <div class="stat-value" id="statQueue">0</div>
        <div class="stat-label">Kuyruk</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon ic-pink"><i class="fa-solid fa-circle-check"></i></div>
        <div class="stat-value" id="statDone">0</div>
        <div class="stat-label">İndirilen</div>
      </div>
    </div>
  </section>

  <!-- Arama Sonuçları -->
  <section class="section" id="results">
    <div class="results-grid" id="resultsGrid">
      <div class="state-box">
        <i class="fa-solid fa-headphones"></i>
        <p>Yukarıdaki arama kutusundan bir şarkı veya sanatçı aratarak başlayın.</p>
      </div>
    </div>
  </section>

  <!-- Özellikler -->
  <section class="section" id="features">
    <div class="section-head">
      <h2>Neler Yapabilirsiniz?</h2>
      <p>Tek ekranda arama, format seçimi ve kuyruk yönetimi</p>
    </div>
    <div class="features-grid">
      <div class="feature-card">
        <div class="stat-icon ic-teal" style="margin:0;"><i class="fa-solid fa-magnifying-glass"></i></div>
        <h3>Anlık YouTube Arama</h3>
        <p>Bağlantı kopyalamanıza gerek kalmadan şarkı adı veya sanatçı yazarak doğrudan sonuçları listeleyin.</p>
      </div>
      <div class="feature-card">
        <div class="stat-icon ic-blue" style="margin:0;"><i class="fa-solid fa-sliders"></i></div>
        <h3>Kalite & Format Seçimi</h3>
        <p>İndirmeden önce MP3 (192 / 320 kbps) veya MP4 (720p / 1080p) seçeneklerini belirleyin.</p>
      </div>
      <div class="feature-card">
        <div class="stat-icon ic-purple" style="margin:0;"><i class="fa-solid fa-layer-group"></i></div>
        <h3>Canlı Kuyruk Takibi</h3>
        <p>Başlattığınız her işlemin durumunu sağ alt köşedeki kuyruk panelinden anlık olarak izleyin.</p>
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

  <!-- Sağ Alt Kuyruk -->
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
    let searchCount = 0;
    let doneCount = 0;

    function updateStats(resultCount) {
      document.getElementById('statSearches').textContent = searchCount;
      if (typeof resultCount === 'number') {
        document.getElementById('statResults').textContent = resultCount;
      }
      document.getElementById('statQueue').textContent = queue.length;
      document.getElementById('statDone').textContent = doneCount;
    }

    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.add('show');
      setTimeout(() => t.classList.remove('show'), 4000);
    }

    function toggleQueue() {
      qOpen = !qOpen;
      document.getElementById('qList').style.display = qOpen ? 'flex' : 'none';
      document.getElementById('qIcon').className = qOpen ? 'fa-solid fa-chevron-down' : 'fa-solid fa-chevron-up';
    }

    function clearQueue() {
      queue = [];
      renderQueue();
      updateStats();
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
          <div style="color:var(--muted); font-size:0.72rem; word-break:break-word;">${escapeHtml(i.detail)}</div>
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
      updateStats();
      showToast(`Hazırlanıyor: ${title}`);

      const url = `/api/download?id=${encodeURIComponent(id)}&type=${type}&quality=${encodeURIComponent(quality)}`;

      fetch(url)
        .then(async res => {
          if (!res.ok) {
            const errData = await res.json().catch(() => ({}));
            throw new Error(errData.error || 'Sunucu indirme engeline takıldı.');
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

          doneCount += 1;
          qItem.status = 'Tamam';
          qItem.cls = 'ok';
          qItem.detail = `${type.toUpperCase()} indirildi`;
          renderQueue();
          updateStats();
          showToast(`İndirildi: ${filename}`);
        })
        .catch(err => {
          qItem.status = 'Engel';
          qItem.cls = 'err';
          qItem.detail = err.message;
          renderQueue();
          showToast(err.message);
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
      grid.innerHTML = `<div class="state-box"><i class="fa-solid fa-spinner fa-spin"></i><p>"${escapeHtml(query)}" aranıyor...</p></div>`;
      document.getElementById('results').scrollIntoView({ behavior: 'smooth', block: 'start' });

      try {
        const res = await fetch('/api/search?q=' + encodeURIComponent(query));
        const data = await res.json();

        searchCount += 1;
        if (!res.ok || !data.results || !data.results.length) {
          updateStats(0);
          grid.innerHTML = `<div class="state-box"><i class="fa-solid fa-circle-exclamation"></i><p>${data.error || 'Sonuç bulunamadı.'}</p></div>`;
          return;
        }

        updateStats(data.results.length);
        grid.innerHTML = data.results.map((v, idx) => `
          <article class="media-card" style="animation-delay:${idx * 0.05}s">
            <div class="thumb">
              <img src="${v.thumbnail}" alt="${escapeHtml(v.title)}" loading="lazy" />
              <span class="duration">${v.duration}</span>
            </div>
            <div class="media-body">
              <h3 class="media-title">${escapeHtml(v.title)}</h3>
              <div class="media-meta">
                <span><i class="fa-solid fa-user"></i> ${escapeHtml(v.channel)}</span>
                <span><i class="fa-solid fa-eye"></i> ${v.views}</span>
              </div>
              <div class="media-actions">
                <button class="dl-btn dl-mp3" onclick="startDownload('${v.id}', '${escapeAttr(v.title)}', 'mp3')">
                  <i class="fa-solid fa-music"></i> MP3 İndir
                </button>
                <button class="dl-btn dl-mp4" onclick="startDownload('${v.id}', '${escapeAttr(v.title)}', 'mp4')">
                  <i class="fa-solid fa-video"></i> MP4 İndir
                </button>
                <button class="dl-yt" title="YouTube'da Aç" onclick="window.open('https://www.youtube.com/watch?v=${v.id}', '_blank')">
                  <i class="fa-brands fa-youtube"></i>
                </button>
              </div>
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

    outtmpl = os.path.join(tmpdir, "%(title)s.%(ext)s")
    base_opts = {
        "outtmpl": outtmpl,
        "noplaylist": True,
        "quiet": True,
        "extractor_args": {
            "youtube": {
                "player_client": ["tv_embedded", "android", "ios", "web"]
            }
        }
    }

    if dl_type == "mp3":
        if has_ffmpeg:
            ydl_opts = {
                **base_opts,
                "format": "bestaudio/best",
                "writethumbnail": True,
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
            ydl_opts = {
                **base_opts,
                "format": "bestaudio[ext=m4a]/bestaudio/best",
            }
    else:
        if has_ffmpeg:
            ydl_opts = {
                **base_opts,
                "format": f"bestvideo[height<={quality}][ext=mp4]+bestaudio[ext=m4a]/best[height<={quality}][ext=mp4]/best[ext=mp4]/best",
                "merge_output_format": "mp4",
                "writethumbnail": True,
                "postprocessors": [
                    {"key": "EmbedThumbnail"},
                    {"key": "FFmpegMetadata"},
                ],
            }
        else:
            ydl_opts = {
                **base_opts,
                "format": f"best[height<={quality}][ext=mp4]/best[ext=mp4]/best",
            }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = safe_filename(info.get("title", "alora_media"))

        files = [
            f for f in os.listdir(tmpdir)
            if not f.endswith((".webp", ".jpg", ".jpeg", ".png", ".part"))
        ]
        if not files:
            return jsonify({"error": "Dosya oluşturulamadı."}), 500

        filepath = os.path.join(tmpdir, files[0])
        ext = os.path.splitext(files[0])[1] or (".mp3" if dl_type == "mp3" else ".mp4")
        return send_file(filepath, as_attachment=True, download_name=f"{title}{ext}")
    except Exception as ex:
        msg = str(ex)
        if "Failed to extract any player response" in msg or "Sign in to confirm" in msg:
            return jsonify({
                "error": "YouTube, bulut sunucu IP'sini geçici olarak engelledi. Sağdaki YouTube ikonundan açabilirsin."
            }), 502
        return jsonify({"error": msg[:160]}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
