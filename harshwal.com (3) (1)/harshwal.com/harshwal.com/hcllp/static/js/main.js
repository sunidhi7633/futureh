// ==========================================
// HARSHWAL & COMPANY - MAIN JAVASCRIPT
// ==========================================

// Get elements
var navToggle = document.getElementById('navToggle');
var navMenu = document.getElementById('navMenu');
var menuOverlay = document.getElementById('menuOverlay');
var closeMenuBtn = document.getElementById('closeMenu');
var navbar = document.getElementById('mainNavbar');

// ==========================================
// NAVBAR SCROLL EFFECT
// ==========================================

function handleNavbarScroll() {
    if (navbar) {
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    }
}

window.addEventListener('scroll', handleNavbarScroll);
window.addEventListener('load', handleNavbarScroll);

// ==========================================
// MOBILE MENU FUNCTIONS
// ==========================================

if (navToggle && navMenu) {
    
    navToggle.onclick = function() {
        navMenu.classList.add('active');
        if (menuOverlay) menuOverlay.classList.add('active');
        navToggle.classList.add('hidden');
        document.body.style.overflow = 'hidden';
    };
    
    function closeMenuFn() {
        navMenu.classList.remove('active');
        if (menuOverlay) menuOverlay.classList.remove('active');
        navToggle.classList.remove('hidden');
        document.body.style.overflow = '';
        
        // Close all dropdowns and megamenus
        document.querySelectorAll('.has-megamenu, .has-dropdown').forEach(function(item) {
            item.classList.remove('active');
        });
        document.querySelectorAll('.megamenu-category').forEach(function(cat) {
            cat.classList.remove('active');
        });
    }
    
    if (closeMenuBtn) {
        closeMenuBtn.onclick = closeMenuFn;
    }
    
    if (menuOverlay) {
        menuOverlay.onclick = closeMenuFn;
    }
}

// ==========================================
// MEGA MENU & DROPDOWN FUNCTIONALITY
// ==========================================

// Mega Menu Toggle
var megamenuItems = document.querySelectorAll('.has-megamenu');
megamenuItems.forEach(function(item) {
    var toggle = item.querySelector('.megamenu-toggle');
    if (toggle) {
        toggle.addEventListener('click', function(e) {
            e.preventDefault();
            
            // Close other megamenus
            megamenuItems.forEach(function(other) {
                if (other !== item) other.classList.remove('active');
            });
            
            // Close regular dropdowns
            document.querySelectorAll('.has-dropdown').forEach(function(dd) {
                dd.classList.remove('active');
            });
            
            // Toggle this megamenu
            item.classList.toggle('active');
        });
    }
});

// Mobile - Category accordion
var categoryHeaders = document.querySelectorAll('.megamenu-category-header');
categoryHeaders.forEach(function(header) {
    header.addEventListener('click', function() {
        var category = this.parentElement;
        var allCategories = document.querySelectorAll('.megamenu-category');
        
        // Close others on mobile
        if (window.innerWidth <= 1024) {
            allCategories.forEach(function(cat) {
                if (cat !== category) cat.classList.remove('active');
            });
        }
        
        category.classList.toggle('active');
    });
});

// Regular Dropdown Toggle
var dropdownItems = document.querySelectorAll('.has-dropdown');
dropdownItems.forEach(function(item) {
    var toggle = item.querySelector('.dropdown-toggle');
    if (toggle) {
        toggle.addEventListener('click', function(e) {
            e.preventDefault();
            
            // Close other dropdowns
            dropdownItems.forEach(function(other) {
                if (other !== item) other.classList.remove('active');
            });
            
            // Close megamenus
            document.querySelectorAll('.has-megamenu').forEach(function(mm) {
                mm.classList.remove('active');
            });
            
            // Toggle this dropdown
            item.classList.toggle('active');
        });
    }
});

// Close menus when clicking outside
document.addEventListener('click', function(e) {
    if (!e.target.closest('.has-megamenu') && !e.target.closest('.has-dropdown')) {
        document.querySelectorAll('.has-megamenu, .has-dropdown').forEach(function(item) {
            item.classList.remove('active');
        });
    }
});

// Close menus on link click
document.querySelectorAll('.megamenu-category ul a, .dropdown-menu a').forEach(function(link) {
    link.addEventListener('click', function() {
        document.querySelectorAll('.has-megamenu, .has-dropdown').forEach(function(item) {
            item.classList.remove('active');
        });
        
        // Close mobile menu
        if (navMenu) navMenu.classList.remove('active');
        if (menuOverlay) menuOverlay.classList.remove('active');
        if (navToggle) navToggle.classList.remove('hidden');
        document.body.style.overflow = '';
    });
});

// Close on Escape key
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        document.querySelectorAll('.has-megamenu, .has-dropdown').forEach(function(item) {
            item.classList.remove('active');
        });
        
        // Close mobile menu on escape
        if (navMenu && navMenu.classList.contains('active')) {
            navMenu.classList.remove('active');
            if (menuOverlay) menuOverlay.classList.remove('active');
            if (navToggle) navToggle.classList.remove('hidden');
            document.body.style.overflow = '';
        }
    }
});

// Handle window resize - close mobile menu when resizing to desktop
window.addEventListener('resize', function() {
    if (window.innerWidth > 1024) {
        if (navMenu) navMenu.classList.remove('active');
        if (menuOverlay) menuOverlay.classList.remove('active');
        if (navToggle) navToggle.classList.remove('hidden');
        document.body.style.overflow = '';
        
        // Reset mobile-specific classes
        document.querySelectorAll('.megamenu-category').forEach(function(cat) {
            cat.classList.remove('active');
        });
    }
});

// ==========================================
// CAROUSEL
// ==========================================

var carousel = document.getElementById('heroCarousel');

if (carousel) {
    var slides = carousel.querySelectorAll('.carousel-slide');
    var dots = carousel.querySelectorAll('.carousel-dot');
    var prevBtn = document.getElementById('carouselPrev');
    var nextBtn = document.getElementById('carouselNext');
    
    if (slides.length > 0) {
        var DURATION = 5000;
        var currentIndex = 0;
        var isPaused = false;
        var startTime = null;
        var animationId = null;
        var elapsed = 0;
        
        for (var i = 0; i < dots.length; i++) {
            var progress = dots[i].querySelector('.progress');
            if (!progress) {
                progress = document.createElement('span');
                progress.className = 'progress';
                dots[i].appendChild(progress);
            }
            progress.style.width = '0%';
        }
        
        function resetAllProgress() {
            for (var i = 0; i < dots.length; i++) {
                var progress = dots[i].querySelector('.progress');
                if (progress) progress.style.width = '0%';
            }
        }
        
        function setProgress(index, percent) {
            if (dots[index]) {
                var progress = dots[index].querySelector('.progress');
                if (progress) progress.style.width = percent + '%';
            }
        }
        
        function goToSlide(index) {
            if (index >= slides.length) index = 0;
            if (index < 0) index = slides.length - 1;
            
            for (var i = 0; i < slides.length; i++) {
                if (i === index) {
                    slides[i].classList.add('active');
                } else {
                    slides[i].classList.remove('active');
                }
            }
            
            for (var i = 0; i < dots.length; i++) {
                if (i === index) {
                    dots[i].classList.add('active');
                } else {
                    dots[i].classList.remove('active');
                }
            }
            
            resetAllProgress();
            currentIndex = index;
            elapsed = 0;
            startTime = null;
        }
        
        function nextSlide() {
            goToSlide(currentIndex + 1);
        }
        
        function prevSlide() {
            goToSlide(currentIndex - 1);
        }
        
        function tick(timestamp) {
            if (!startTime) startTime = timestamp;
            
            if (!isPaused && !document.hidden) {
                elapsed = timestamp - startTime;
                var progress = Math.min((elapsed / DURATION) * 100, 100);
                setProgress(currentIndex, progress);
                
                if (elapsed >= DURATION) {
                    nextSlide();
                    startTime = timestamp;
                    elapsed = 0;
                }
            } else {
                startTime = timestamp - elapsed;
            }
            
            animationId = requestAnimationFrame(tick);
        }
        
        function startAnimation() {
            if (animationId) cancelAnimationFrame(animationId);
            startTime = null;
            elapsed = 0;
            animationId = requestAnimationFrame(tick);
        }
        
        function restartAnimation() {
            startTime = null;
            elapsed = 0;
            setProgress(currentIndex, 0);
        }
        
        if (prevBtn) {
            prevBtn.onclick = function(e) {
                e.preventDefault();
                prevSlide();
                restartAnimation();
            };
        }
        
        if (nextBtn) {
            nextBtn.onclick = function(e) {
                e.preventDefault();
                nextSlide();
                restartAnimation();
            };
        }
        
        for (var i = 0; i < dots.length; i++) {
            (function(index) {
                dots[index].onclick = function(e) {
                    e.preventDefault();
                    goToSlide(index);
                    restartAnimation();
                };
            })(i);
        }
        
        document.addEventListener('visibilitychange', function() {
            isPaused = document.hidden;
        });
        
        var touchStartX = 0;
        
        carousel.addEventListener('touchstart', function(e) {
            touchStartX = e.changedTouches[0].screenX;
        }, { passive: true });
        
        carousel.addEventListener('touchend', function(e) {
            var diff = touchStartX - e.changedTouches[0].screenX;
            if (Math.abs(diff) > 50) {
                if (diff > 0) {
                    nextSlide();
                } else {
                    prevSlide();
                }
                restartAnimation();
            }
        }, { passive: true });
        
        goToSlide(0);
        startAnimation();
    }
}

// ==========================================
// STATS COUNTER ANIMATION
// ==========================================

var statNumbers = document.querySelectorAll('.stat-number');
var statsSection = document.getElementById('stats');

if (statsSection && statNumbers.length > 0) {
    var animated = false;
    
    function animateCounter(element, target, suffix) {
        var start = 0;
        var duration = 2000;
        var startTime = null;
        
        function easeOutQuad(t) {
            return t * (2 - t);
        }
        
        function updateCounter(currentTime) {
            if (!startTime) startTime = currentTime;
            var elapsed = currentTime - startTime;
            var progress = Math.min(elapsed / duration, 1);
            var easedProgress = easeOutQuad(progress);
            var current = Math.floor(easedProgress * target);
            
            element.textContent = current + suffix;
            
            if (progress < 1) {
                requestAnimationFrame(updateCounter);
            } else {
                element.textContent = target + suffix;
            }
        }
        
        requestAnimationFrame(updateCounter);
    }
    
    function startCounters() {
        if (animated) return;
        
        var rect = statsSection.getBoundingClientRect();
        var windowHeight = window.innerHeight;
        
        if (rect.top < windowHeight * 0.8 && rect.bottom > 0) {
            animated = true;
            
            for (var i = 0; i < statNumbers.length; i++) {
                (function(stat) {
                    var text = stat.textContent.trim();
                    var suffix = '';
                    var number = 0;
                    
                    if (text.indexOf('+') !== -1) {
                        suffix = '+';
                        number = parseInt(text.replace('+', ''));
                    } else {
                        number = parseInt(text);
                    }
                    
                    stat.textContent = '0' + suffix;
                    animateCounter(stat, number, suffix);
                })(statNumbers[i]);
            }
        }
    }
    
    window.addEventListener('scroll', startCounters);
    startCounters();
}

// ==========================================
// TESTIMONIAL SLIDER
// ==========================================

function initTestimonialSlider() {
    var testimonialSlides = document.querySelectorAll('.testimonial-slide');
    var prevBtn = document.getElementById('testimonialPrev');
    var nextBtn = document.getElementById('testimonialNext');
    var orbitAvatars = document.querySelectorAll('.orbit-avatar');
    var centerAvatar = document.querySelector('.center-avatar img');
    
    if (testimonialSlides.length === 0) return;
    
    var currentIndex = 0;
    
    var avatarImages = [
        'https://images.unsplash.com/photo-1560250097-0b93528c311a?w=200&h=200&fit=crop&crop=face',
        'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=200&h=200&fit=crop&crop=face',
        'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=200&h=200&fit=crop&crop=face',
        'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=200&h=200&fit=crop&crop=face',
        'https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=200&h=200&fit=crop&crop=face'
    ];
    
    function goToTestimonial(index) {
        if (index >= testimonialSlides.length) index = 0;
        if (index < 0) index = testimonialSlides.length - 1;
        
        for (var i = 0; i < testimonialSlides.length; i++) {
            if (i === index) {
                testimonialSlides[i].classList.add('active');
            } else {
                testimonialSlides[i].classList.remove('active');
            }
        }
        
        if (centerAvatar && avatarImages[index]) {
            centerAvatar.style.opacity = '0';
            setTimeout(function() {
                centerAvatar.src = avatarImages[index];
                centerAvatar.style.opacity = '1';
            }, 200);
        }
        
        for (var i = 0; i < orbitAvatars.length; i++) {
            if (i === index) {
                orbitAvatars[i].classList.add('active');
            } else {
                orbitAvatars[i].classList.remove('active');
            }
        }
        
        currentIndex = index;
    }
    
    if (prevBtn) {
        prevBtn.onclick = function() {
            goToTestimonial(currentIndex - 1);
        };
    }
    
    if (nextBtn) {
        nextBtn.onclick = function() {
            goToTestimonial(currentIndex + 1);
        };
    }
    
    for (var i = 0; i < orbitAvatars.length; i++) {
        (function(index) {
            orbitAvatars[index].onclick = function() {
                goToTestimonial(index);
            };
        })(i);
    }
    
    var autoRotate = setInterval(function() {
        goToTestimonial(currentIndex + 1);
    }, 6000);
    
    var testimonialWrapper = document.querySelector('.testimonials-wrapper');
    if (testimonialWrapper) {
        testimonialWrapper.addEventListener('mouseenter', function() {
            clearInterval(autoRotate);
        });
        
        testimonialWrapper.addEventListener('mouseleave', function() {
            autoRotate = setInterval(function() {
                goToTestimonial(currentIndex + 1);
            }, 6000);
        });
    }
    
    goToTestimonial(0);
}

initTestimonialSlider();

// ==========================================
// RFP MODAL
// ==========================================

(function() {
    var rfpModalOverlay = document.getElementById('rfpModalOverlay');
    var rfpModalClose = document.getElementById('rfpModalClose');
    var openRfpModalBtn = document.getElementById('openRfpModal');
    
    function openRfpModal() {
        if (rfpModalOverlay) {
            rfpModalOverlay.classList.add('active');
            document.body.style.overflow = 'hidden';
        }
    }
    
    function closeRfpModal() {
        if (rfpModalOverlay) {
            rfpModalOverlay.classList.remove('active');
            document.body.style.overflow = '';
        }
    }
    
    if (openRfpModalBtn) {
        openRfpModalBtn.addEventListener('click', function(e) {
            e.preventDefault();
            openRfpModal();
        });
    }
    
    if (rfpModalClose) {
        rfpModalClose.addEventListener('click', function(e) {
            e.preventDefault();
            closeRfpModal();
        });
    }
    
    if (rfpModalOverlay) {
        rfpModalOverlay.addEventListener('click', function(e) {
            if (e.target === rfpModalOverlay) {
                closeRfpModal();
            }
        });
    }
    
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape' && rfpModalOverlay && rfpModalOverlay.classList.contains('active')) {
            closeRfpModal();
        }
    });
    
    var rfpForm = document.getElementById('rfpForm');
    if (rfpForm) {
        var hasErrors = rfpForm.querySelectorAll('.rfp-field-error').length > 0;
        if (hasErrors) {
            openRfpModal();
        }
    }
})();

// ==========================================
// AUTO-DISMISS TOASTS
// ==========================================

(function() {
    var toasts = document.querySelectorAll('.toast');
    toasts.forEach(function(toast) {
        setTimeout(function() {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(50px)';
            setTimeout(function() {
                toast.remove();
            }, 300);
        }, 5000);
    });
})();

// ==========================================
// GLOBAL SCROLL REVEAL
// Elements below the fold fade+slide into view
// ==========================================
(function () {
    if (!window.IntersectionObserver) return;

    var SELECTORS = [
        '.news-card', '.fp-block', '.office-block',
        '.job-post', '.labor-item',
        '.svc-card', '.svc-section-block', '.svc-rich-block',
        '.ind-card', '.ind-block', '.drives-card'
    ].join(', ');

    var els = document.querySelectorAll(SELECTORS);
    if (!els.length) return;

    var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
            if (entry.isIntersecting) {
                entry.target.classList.remove('sr-hidden');
                entry.target.classList.add('sr-visible');
                io.unobserve(entry.target);
            }
        });
    }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });

    els.forEach(function (el) {
        // Only animate elements that start below the visible area
        if (el.getBoundingClientRect().top > window.innerHeight * 0.92) {
            el.classList.add('sr-hidden');
            io.observe(el);
        }
    });
}());

// ==========================================
// VIDEO AUTOPLAY ON SCROLL
// Plays video when 25% visible, pauses when gone
// ==========================================
(function () {
    if (!window.IntersectionObserver) return;

    var videos = document.querySelectorAll('video');
    if (!videos.length) return;

    var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
            if (entry.isIntersecting) {
                entry.target.play().catch(function () {});
            } else {
                entry.target.pause();
            }
        });
    }, { threshold: 0.25 });

    videos.forEach(function (v) { io.observe(v); });
}());

// ==========================================
// 3D CARD TILT ON HOVER (desktop only)
// Applies perspective tilt based on cursor position
// ==========================================
(function () {
    if (window.innerWidth < 992) return;

    var CARD_SEL = [
        '.news-card', '.fp-block',
        '.job-post',
        '.ind-card', '.drives-card',
        '.labor-item', '.svc-card'
    ].join(', ');

    var cards = document.querySelectorAll(CARD_SEL);

    cards.forEach(function (card) {
        card.classList.add('tilt-3d');

        card.addEventListener('mousemove', function (e) {
            var r  = card.getBoundingClientRect();
            var rx = ((e.clientY - r.top  - r.height / 2) / (r.height / 2)) * -6;
            var ry = ((e.clientX - r.left - r.width  / 2) / (r.width  / 2)) *  6;
            card.style.transition = 'transform 0.08s ease';
            card.style.transform  =
                'perspective(800px) rotateX(' + rx + 'deg) rotateY(' + ry + 'deg) translateZ(6px)';
        });

        card.addEventListener('mouseleave', function () {
            card.style.transition = 'transform 0.4s ease';
            card.style.transform  = '';
        });
    });
}());

