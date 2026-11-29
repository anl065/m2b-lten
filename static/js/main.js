document.addEventListener('DOMContentLoaded', function () {
  // --- 1. FLOATING FIRE EMBERS CANVAS ENGINE (AAA GAMING EFFECT) ---
  const canvas = document.getElementById('emberCanvas');
  if (canvas) {
    const ctx = canvas.getContext('2d');
    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    window.addEventListener('resize', () => {
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    });

    const particles = [];
    const particleCount = Math.min(50, Math.floor(width / 30));

    class Ember {
      constructor() {
        this.reset();
      }

      reset() {
        this.x = Math.random() * width;
        this.y = height + Math.random() * 50;
        this.size = Math.random() * 2.5 + 1;
        this.speedY = Math.random() * 1.2 + 0.4;
        this.speedX = (Math.random() - 0.5) * 0.8;
        this.alpha = Math.random() * 0.8 + 0.2;
        this.fade = Math.random() * 0.005 + 0.002;
        // Ember colors: amber, orange-red, gold
        const colors = [
          [245, 158, 11], // Gold
          [239, 68, 68],  // Red
          [217, 119, 6],  // Amber
          [251, 191, 36]  // Yellow-gold
        ];
        this.color = colors[Math.floor(Math.random() * colors.length)];
      }

      update() {
        this.y -= this.speedY;
        this.x += this.speedX + Math.sin(this.y * 0.02) * 0.3;
        this.alpha -= this.fade;

        if (this.alpha <= 0 || this.y < -10) {
          this.reset();
        }
      }

      draw() {
        ctx.save();
        ctx.globalAlpha = Math.max(0, this.alpha);
        ctx.shadowBlur = 10;
        ctx.shadowColor = `rgb(${this.color[0]}, ${this.color[1]}, ${this.color[2]})`;
        ctx.fillStyle = `rgb(${this.color[0]}, ${this.color[1]}, ${this.color[2]})`;
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
    }

    for (let i = 0; i < particleCount; i++) {
      const p = new Ember();
      p.y = Math.random() * height; // initial spread
      particles.push(p);
    }

    function animateEmbers() {
      ctx.clearRect(0, 0, width, height);
      particles.forEach((p) => {
        p.update();
        p.draw();
      });
      requestAnimationFrame(animateEmbers);
    }
    animateEmbers();
  }

  // --- 2. COUNTDOWN TIMERS ---
  const timerElements = document.querySelectorAll('[data-countdown]');

  function updateCountdowns() {
    const now = new Date().getTime();

    timerElements.forEach((el) => {
      const targetDateStr = el.getAttribute('data-countdown');
      if (!targetDateStr) return;

      const targetTime = new Date(targetDateStr.replace(' ', 'T')).getTime();
      const distance = targetTime - now;

      if (distance < 0) {
        el.innerHTML = '<span class="status-live-pulse"><i class="fa-solid fa-circle"></i> CANLI / YAYINDA</span>';
        el.classList.add('started');
      } else {
        const days = Math.floor(distance / (1000 * 60 * 60 * 24));
        const hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
        const minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
        const seconds = Math.floor((distance % (1000 * 60)) / 1000);

        el.innerHTML = `
          <div class="countdown-digits">
            <span class="c-unit"><strong>${days}</strong><small>GÜN</small></span>
            <span class="c-sep">:</span>
            <span class="c-unit"><strong>${String(hours).padStart(2, '0')}</strong><small>SAAT</small></span>
            <span class="c-sep">:</span>
            <span class="c-unit"><strong>${String(minutes).padStart(2, '0')}</strong><small>DAK</small></span>
            <span class="c-sep">:</span>
            <span class="c-unit glow-sec"><strong>${String(seconds).padStart(2, '0')}</strong><small>SN</small></span>
          </div>
        `;
      }
    });
  }

  if (timerElements.length > 0) {
    updateCountdowns();
    setInterval(updateCountdowns, 1000);
  }

  // --- 3. LIVE INTERACTIVE HYPE & VOTE SYSTEM (AJAX) ---
  document.querySelectorAll('.btn-vote-hype').forEach((btn) => {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      const serverId = this.getAttribute('data-server-id');
      if (!serverId) return;

      const countSpan = this.querySelector('.vote-count');
      const heartIcon = this.querySelector('i');

      fetch(`/api/vote/${serverId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      })
        .then((res) => res.json())
        .then((data) => {
          if (data.success) {
            if (countSpan) countSpan.textContent = data.votes_count;
            this.classList.add('voted');
            heartIcon.classList.remove('fa-regular');
            heartIcon.classList.add('fa-solid');

            // Floating feedback toast
            showToast(data.message, 'success');
          } else {
            showToast(data.message, 'info');
          }
        })
        .catch(() => {
          showToast('Bağlantı hatası oluştu.', 'error');
        });
    });
  });

  // --- 4. REAL-TIME SEARCH & TAB FILTER ENGINE ---
  const searchInput = document.getElementById('serverSearchInput');
  const tabButtons = document.querySelectorAll('.filter-tab-btn');
  const serverCards = document.querySelectorAll('.filterable-server-card');
  const resultCounter = document.getElementById('searchResultCount');

  let currentTab = 'all';
  let currentSearch = '';

  function applyFilters() {
    let visibleCount = 0;

    serverCards.forEach((card) => {
      const type = (card.getAttribute('data-type') || '').toLowerCase();
      const tags = (card.getAttribute('data-tags') || '').toLowerCase();
      const name = (card.getAttribute('data-name') || '').toLowerCase();
      const isThisWeek = card.getAttribute('data-this-week') === '1';

      // Check tab filter
      let matchesTab = false;
      if (currentTab === 'all') matchesTab = true;
      else if (currentTab === 'this_week') matchesTab = isThisWeek;
      else if (type.includes(currentTab.toLowerCase())) matchesTab = true;

      // Check text search
      let matchesSearch = true;
      if (currentSearch) {
        matchesSearch = name.includes(currentSearch) || type.includes(currentSearch) || tags.includes(currentSearch);
      }

      if (matchesTab && matchesSearch) {
        card.style.display = 'flex';
        visibleCount++;
      } else {
        card.style.display = 'none';
      }
    });

    if (resultCounter) {
      resultCounter.textContent = `${visibleCount} sunucu listeleniyor`;
    }
  }

  if (searchInput) {
    searchInput.addEventListener('input', function () {
      currentSearch = this.value.trim().toLowerCase();
      applyFilters();
    });
  }

  tabButtons.forEach((btn) => {
    btn.addEventListener('click', function () {
      tabButtons.forEach((b) => b.classList.remove('active'));
      this.classList.add('active');
      currentTab = this.getAttribute('data-filter');
      applyFilters();
    });
  });

  // --- 5. THEATER VIDEO MODAL ---
  const modal = document.getElementById('videoTheaterModal');
  const modalIframe = document.getElementById('theaterModalIframe');
  const modalTitle = document.getElementById('theaterModalTitle');
  const modalClose = document.getElementById('theaterModalClose');

  document.querySelectorAll('.open-video-modal').forEach((trigger) => {
    trigger.addEventListener('click', function (e) {
      e.preventDefault();
      const videoId = this.getAttribute('data-video-id');
      const title = this.getAttribute('data-video-title') || 'Metin2 Özel Tanıtım & Röportaj';

      if (modal && modalIframe) {
        modalIframe.src = `https://www.youtube-nocookie.com/embed/${videoId}?autoplay=1&rel=0`;
        if (modalTitle) modalTitle.textContent = title;
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';
      }
    });
  });

  if (modalClose) {
    modalClose.addEventListener('click', closeTheaterModal);
  }
  if (modal) {
    modal.addEventListener('click', function (e) {
      if (e.target === modal) closeTheaterModal();
    });
  }

  function closeTheaterModal() {
    if (modal && modalIframe) {
      modalIframe.src = '';
      modal.classList.remove('active');
      document.body.style.overflow = 'auto';
    }
  }

  // --- TOAST NOTIFICATIONS ---
  function showToast(message, type) {
    let container = document.getElementById('toastContainer');
    if (!container) {
      container = document.createElement('div');
      container.id = 'toastContainer';
      container.className = 'toast-container';
      document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = `toast-item toast-${type}`;
    toast.innerHTML = `<i class="fa-solid fa-fire"></i> <span>${message}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
      toast.classList.add('fade-out');
      setTimeout(() => toast.remove(), 400);
    }, 3000);
  }
});
