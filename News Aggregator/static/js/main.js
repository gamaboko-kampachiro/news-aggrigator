// Main JavaScript for NewsAggregator

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all functionality
    initDarkMode();
    initSaveArticles();
    initSearchDebounce();
    initTooltips();
    initAutoHideAlerts();
    initLazyLoading();
    initScrollToTop();
    initReadingTime();
});

// Dark Mode Toggle
function initDarkMode() {
    const darkModeToggle = document.getElementById('dark-mode-toggle');
    const darkModeIcon = document.getElementById('dark-mode-icon');
    const body = document.body;
    
    if (!darkModeToggle) return;

    // Check localStorage for saved preference
    const savedTheme = localStorage.getItem('darkMode');
    if (savedTheme === 'true') {
        body.classList.add('dark-mode');
        updateDarkModeIcon(true);
    }

    darkModeToggle.addEventListener('click', function() {
        body.classList.toggle('dark-mode');
        const isDarkMode = body.classList.contains('dark-mode');
        
        localStorage.setItem('darkMode', isDarkMode);
        updateDarkModeIcon(isDarkMode);
        
        // Update user preference via AJAX if user is logged in
        if (document.querySelector('[data-user-authenticated]')) {
            updateUserDarkModePreference(isDarkMode);
        }
    });

    function updateDarkModeIcon(isDarkMode) {
        if (darkModeIcon) {
            darkModeIcon.className = isDarkMode ? 'fas fa-sun' : 'fas fa-moon';
        }
    }

    function updateUserDarkModePreference(isDarkMode) {
        fetch('/api/update-dark-mode/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            },
            body: JSON.stringify({ dark_mode: isDarkMode })
        }).catch(error => console.log('Dark mode preference update failed:', error));
    }
}

// Save Articles Functionality
function initSaveArticles() {
    const saveButtons = document.querySelectorAll('.save-article-btn');
    
    saveButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            
            if (!isUserAuthenticated()) {
                showToast('Please log in to save articles', 'warning');
                return;
            }
            
            const articleId = this.getAttribute('data-article-id');
            const icon = this.querySelector('i');
            const originalClass = icon.className;
            
            // Show loading state
            icon.className = 'fas fa-spinner fa-spin';
            this.disabled = true;
            
            fetch('/api/toggle-save/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': getCookie('csrftoken'),
                },
                body: 'article_id=' + articleId
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    if (data.is_saved) {
                        icon.className = 'fas fa-bookmark';
                        this.classList.replace('btn-outline-primary', 'btn-primary');
                    } else {
                        icon.className = 'far fa-bookmark';
                        this.classList.replace('btn-primary', 'btn-outline-primary');
                    }
                    showToast(data.message, 'success');
                } else {
                    icon.className = originalClass;
                    showToast(data.message, 'error');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                icon.className = originalClass;
                showToast('An error occurred. Please try again.', 'error');
            })
            .finally(() => {
                this.disabled = false;
            });
        });
    });
}

// Search with Debounce
function initSearchDebounce() {
    const searchInput = document.querySelector('input[name="q"]');
    const searchForm = searchInput?.closest('form');
    
    if (!searchInput || !searchForm) return;

    let debounceTimer;
    
    searchInput.addEventListener('input', function() {
        clearTimeout(debounceTimer);
        
        if (this.value.length >= 3) {
            debounceTimer = setTimeout(() => {
                // Show search suggestions
                showSearchSuggestions(this.value);
            }, 300);
        }
    });

    // Hide suggestions when clicking outside
    document.addEventListener('click', function(e) {
        if (!e.target.closest('.search-suggestions')) {
            hideSearchSuggestions();
        }
    });
}

function showSearchSuggestions(query) {
    // Implementation for search suggestions
    // This would typically fetch suggestions from the server
    console.log('Searching for:', query);
}

function hideSearchSuggestions() {
    const suggestions = document.querySelector('.search-suggestions');
    if (suggestions) {
        suggestions.remove();
    }
}

// Bootstrap Tooltips
function initTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Auto Hide Alerts
function initAutoHideAlerts() {
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    
    alerts.forEach(alert => {
        setTimeout(() => {
            if (alert.parentNode) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        }, 5000);
    });
}

// Lazy Loading for Images
function initLazyLoading() {
    const images = document.querySelectorAll('img[loading="lazy"]');
    
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src || img.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });

        images.forEach(img => imageObserver.observe(img));
    }
}

// Scroll to Top Button
function initScrollToTop() {
    const scrollButton = createScrollToTopButton();
    
    window.addEventListener('scroll', function() {
        if (window.pageYOffset > 300) {
            scrollButton.style.display = 'block';
        } else {
            scrollButton.style.display = 'none';
        }
    });
    
    scrollButton.addEventListener('click', function() {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
}

function createScrollToTopButton() {
    const button = document.createElement('button');
    button.innerHTML = '<i class="fas fa-arrow-up"></i>';
    button.className = 'btn btn-primary scroll-to-top';
    button.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        display: none;
        z-index: 1000;
        border-radius: 50%;
        width: 50px;
        height: 50px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.3);
    `;
    
    document.body.appendChild(button);
    return button;
}

// Reading Time Calculator
function initReadingTime() {
    const articles = document.querySelectorAll('.article-content');
    
    articles.forEach(article => {
        const text = article.textContent || article.innerText;
        const wordsPerMinute = 200;
        const wordCount = text.trim().split(/\s+/).length;
        const readingTime = Math.ceil(wordCount / wordsPerMinute);
        
        const readingTimeElement = article.querySelector('.reading-time');
        if (readingTimeElement) {
            readingTimeElement.textContent = `${readingTime} min read`;
        }
    });
}

// Toast Notification System
function showToast(message, type = 'info', duration = 3000) {
    const toastContainer = getOrCreateToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${getBootstrapColorClass(type)} border-0`;
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');
    
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                <i class="fas ${getToastIcon(type)} me-2"></i>
                ${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    toastContainer.appendChild(toast);
    
    const bsToast = new bootstrap.Toast(toast, { delay: duration });
    bsToast.show();
    
    toast.addEventListener('hidden.bs.toast', function() {
        toast.remove();
    });
}

function getOrCreateToastContainer() {
    let container = document.querySelector('.toast-container');
    
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container position-fixed top-0 end-0 p-3';
        container.style.zIndex = '9999';
        document.body.appendChild(container);
    }
    
    return container;
}

function getBootstrapColorClass(type) {
    const colors = {
        success: 'success',
        error: 'danger',
        warning: 'warning',
        info: 'info'
    };
    return colors[type] || 'info';
}

function getToastIcon(type) {
    const icons = {
        success: 'fa-check-circle',
        error: 'fa-exclamation-circle',
        warning: 'fa-exclamation-triangle',
        info: 'fa-info-circle'
    };
    return icons[type] || 'fa-info-circle';
}

// Utility Functions
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function isUserAuthenticated() {
    return document.querySelector('[data-user-authenticated]') !== null;
}

// Keyboard Shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl+K or Cmd+K for search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        const searchInput = document.querySelector('input[name="q"]');
        if (searchInput) {
            searchInput.focus();
        }
    }
    
    // Escape to close modals/dropdowns
    if (e.key === 'Escape') {
        // Close any open dropdowns
        const openDropdowns = document.querySelectorAll('.dropdown-menu.show');
        openDropdowns.forEach(dropdown => {
            const dropdownButton = dropdown.previousElementSibling;
            if (dropdownButton) {
                bootstrap.Dropdown.getInstance(dropdownButton)?.hide();
            }
        });
    }
});

// PWA Support
if ('serviceWorker' in navigator) {
    window.addEventListener('load', function() {
        navigator.serviceWorker.register('/static/js/sw.js')
            .then(function(registration) {
                console.log('ServiceWorker registration successful');
            })
            .catch(function(err) {
                console.log('ServiceWorker registration failed');
            });
    });
}

// Performance Optimization: Smooth Scrolling
function smoothScrollTo(element) {
    element.scrollIntoView({
        behavior: 'smooth',
        block: 'start'
    });
}

// Analytics (placeholder for future implementation)
function trackEvent(category, action, label) {
    // Google Analytics or other tracking service integration
    console.log('Track event:', category, action, label);
}

// Export functions for use in other scripts
window.NewsAggregator = {
    showToast,
    smoothScrollTo,
    trackEvent,
    getCookie
};