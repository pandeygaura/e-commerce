/* ============================================================
   main.js — ShopEasy Client-Side Scripts
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {

  // ── Auto-dismiss flash alerts after 4s ──────────────────
  document.querySelectorAll('.alert').forEach(alert => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      bsAlert.close();
    }, 4000);
  });

  // ── Navbar shadow on scroll ──────────────────────────────
  const nav = document.getElementById('mainNav');
  if (nav) {
    window.addEventListener('scroll', () => {
      nav.style.boxShadow = window.scrollY > 30
        ? '0 4px 24px rgba(0,0,0,.35)'
        : '0 2px 16px rgba(0,0,0,.25)';
    }, { passive: true });
  }

  // ── Product card entrance animation ─────────────────────
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry, i) => {
      if (entry.isIntersecting) {
        setTimeout(() => {
          entry.target.style.opacity    = '1';
          entry.target.style.transform  = 'translateY(0)';
        }, i * 60);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.product-card').forEach(card => {
    card.style.opacity   = '0';
    card.style.transform = 'translateY(20px)';
    card.style.transition = 'opacity .4s ease, transform .4s ease';
    observer.observe(card);
  });

  // ── Back-to-top button ───────────────────────────────────
  const btt = document.createElement('button');
  btt.id        = 'backToTop';
  btt.innerHTML = '<i class="bi bi-arrow-up"></i>';
  btt.title     = 'Back to top';
  btt.style.cssText = `
    position: fixed; bottom: 24px; right: 24px; z-index: 999;
    background: var(--primary); color: #fff; border: none;
    width: 44px; height: 44px; border-radius: 50%;
    font-size: 1.1rem; cursor: pointer;
    box-shadow: 0 4px 16px rgba(0,0,0,.25);
    display: none; align-items: center; justify-content: center;
    transition: opacity .3s, transform .3s;
  `;
  document.body.appendChild(btt);

  window.addEventListener('scroll', () => {
    btt.style.display = window.scrollY > 300 ? 'flex' : 'none';
  }, { passive: true });

  btt.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

  // ── Tooltip init (Bootstrap) ─────────────────────────────
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
    new bootstrap.Tooltip(el);
  });

});
