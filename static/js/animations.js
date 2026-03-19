/**
 * Clubix — Animations & Interactions
 * Scroll effects, parallax, staggered reveals, flip card
 */

document.addEventListener('DOMContentLoaded', () => {
    initScrollReveal();
    initNavbarScroll();
    initFlipCards();
    initMobileNav();
    initAutoHideMessages();
});

/* ---- Staggered Fade-in on Scroll (IntersectionObserver) ---- */
function initScrollReveal() {
    const elements = document.querySelectorAll('.fade-in-up');
    if (!elements.length) return;

    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry, index) => {
                if (entry.isIntersecting) {
                    // Stagger each element's animation
                    const delay = entry.target.dataset.delay || index * 100;
                    setTimeout(() => {
                        entry.target.classList.add('visible');
                    }, delay);
                    observer.unobserve(entry.target);
                }
            });
        },
        {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px',
        }
    );

    elements.forEach((el, i) => {
        el.dataset.delay = i * 120;
        observer.observe(el);
    });
}

/* ---- Navbar Scroll Effect (shrink/blur on scroll) ---- */
function initNavbarScroll() {
    const navbar = document.querySelector('.navbar');
    if (!navbar) return;

    let lastScrollY = 0;

    window.addEventListener('scroll', () => {
        const scrollY = window.scrollY;

        if (scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }

        lastScrollY = scrollY;
    }, { passive: true });
}

/* ---- Parallax Effect on Hero ---- */
window.addEventListener('scroll', () => {
    const parallaxElements = document.querySelectorAll('.parallax-layer');
    const scrollY = window.scrollY;

    parallaxElements.forEach((el) => {
        const speed = el.dataset.parallaxSpeed || 0.3;
        el.style.transform = `translateY(${scrollY * speed}px)`;
    });
}, { passive: true });

/* ---- Flip Card Toggle ---- */
function initFlipCards() {
    const flipCards = document.querySelectorAll('.flip-card');

    flipCards.forEach((card) => {
        card.addEventListener('click', () => {
            card.classList.toggle('flipped');
        });
    });
}

/* ---- Mobile Nav Toggle ---- */
function initMobileNav() {
    const toggle = document.querySelector('.nav-toggle');
    const links = document.querySelector('.navbar-links');

    if (!toggle || !links) return;

    toggle.addEventListener('click', () => {
        links.classList.toggle('open');
        toggle.textContent = links.classList.contains('open') ? '✕' : '☰';
    });

    // Close menu on link click
    links.querySelectorAll('a').forEach((link) => {
        link.addEventListener('click', () => {
            links.classList.remove('open');
            toggle.textContent = '☰';
        });
    });
}

/* ---- Auto-hide messages after 4 seconds ---- */
function initAutoHideMessages() {
    const messages = document.querySelectorAll('.message');
    messages.forEach((msg) => {
        setTimeout(() => {
            msg.style.opacity = '0';
            msg.style.transform = 'translateX(60px)';
            setTimeout(() => msg.remove(), 400);
        }, 4000);
    });
}

/* ---- Smooth counter animation for stat values ---- */
function animateCounters() {
    const counters = document.querySelectorAll('.stat-value[data-count]');

    counters.forEach((counter) => {
        const target = parseInt(counter.dataset.count, 10);
        const duration = 1500;
        const start = 0;
        const startTime = performance.now();

        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);

            // Ease-out cubic
            const eased = 1 - Math.pow(1 - progress, 3);
            counter.textContent = Math.round(start + (target - start) * eased);

            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }

        const observer = new IntersectionObserver(
            (entries) => {
                if (entries[0].isIntersecting) {
                    requestAnimationFrame(update);
                    observer.unobserve(counter);
                }
            },
            { threshold: 0.5 }
        );

        observer.observe(counter);
    });
}

// Call counter animation on load
document.addEventListener('DOMContentLoaded', animateCounters);
