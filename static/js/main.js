// Main JavaScript for KinoBox.uz

// Global variables
let currentSlide = 0
let totalSlides = 0
let carouselInterval

// Utility functions
function getCookie(name) {
  const value = `; ${document.cookie}`
  const parts = value.split(`; ${name}=`)
  if (parts.length === 2) return parts.pop().split(";").shift()
}

function isUserAuthenticated() {
  return document.querySelector(".user-menu") !== null
}

function showLoginModal() {
  const modal = document.createElement("div")
  modal.className = "auth-modal"
  modal.innerHTML = `
    <div class="modal-overlay">
      <div class="modal-content">
        <h2>Kirish talab etiladi</h2>
        <p>Bu funksiyadan foydalanish uchun hisobingizga kirishingiz kerak.</p>
        <div class="modal-actions">
          <a href="/login/" class="btn btn-primary">Kirish</a>
          <a href="/register/" class="btn btn-secondary">Ro'yxatdan o'tish</a>
          <button class="btn btn-text" onclick="closeModal()">Bekor qilish</button>
        </div>
      </div>
    </div>
  `

  document.body.appendChild(modal)

  // Close modal on overlay click
  modal.querySelector(".modal-overlay").addEventListener("click", (e) => {
    if (e.target === e.currentTarget) {
      closeModal()
    }
  })
}

function closeModal() {
  const modals = document.querySelectorAll(".auth-modal, .modal")
  modals.forEach((modal) => {
    if (modal.style.display !== "none") {
      modal.remove()
    }
  })
}

// Initialize on page load
document.addEventListener("DOMContentLoaded", () => {
  initializeCarousel()
  initializeNavbar()
  initializeMessages()
  initializeLazyLoading()
  optimizePerformance()
})

// Navbar functionality
function initializeNavbar() {
  const navbar = document.querySelector(".navbar")

  window.addEventListener("scroll", () => {
    if (window.scrollY > 100) {
      navbar.classList.add("scrolled")
    } else {
      navbar.classList.remove("scrolled")
    }
  })
}

// Carousel functionality
function initializeCarousel() {
  const carousel = document.getElementById("heroCarousel")
  const indicators = document.querySelectorAll(".indicator")

  if (!carousel) return

  totalSlides = carousel.children.length

  if (totalSlides === 0) return

  // Auto-play carousel
  startCarouselAutoplay()

  // Pause on hover
  carousel.addEventListener("mouseenter", stopCarouselAutoplay)
  carousel.addEventListener("mouseleave", startCarouselAutoplay)
}

function startCarouselAutoplay() {
  carouselInterval = setInterval(() => {
    nextSlide()
  }, 5000)
}

function stopCarouselAutoplay() {
  clearInterval(carouselInterval)
}

function nextSlide() {
  currentSlide = (currentSlide + 1) % totalSlides
  updateCarousel()
}

function prevSlide() {
  currentSlide = (currentSlide - 1 + totalSlides) % totalSlides
  updateCarousel()
}

function goToSlide(index) {
  currentSlide = index
  updateCarousel()
}

function updateCarousel() {
  const carousel = document.getElementById("heroCarousel")
  const indicators = document.querySelectorAll(".indicator")

  if (!carousel) return

  const translateX = -currentSlide * 100
  carousel.style.transform = `translateX(${translateX}%)`

  // Update indicators
  indicators.forEach((indicator, index) => {
    indicator.classList.toggle("active", index === currentSlide)
  })
}

// Movie slider functionality
function slideLeft(listId) {
  const list = document.getElementById(listId)
  if (!list) return

  const cardWidth = 220 + 16 // card width + gap
  const scrollAmount = cardWidth * 3

  list.scrollBy({
    left: -scrollAmount,
    behavior: "smooth",
  })
}

function slideRight(listId) {
  const list = document.getElementById(listId)
  if (!list) return

  const cardWidth = 220 + 16 // card width + gap
  const scrollAmount = cardWidth * 3

  list.scrollBy({
    left: scrollAmount,
    behavior: "smooth",
  })
}

// Movie modal functionality
function openMovie(movieId) {
  const modal = document.getElementById("movieModal")
  const modalContent = document.getElementById("modalContent")

  // Show loading
  modalContent.innerHTML = '<div class="loading-container"><div class="loading"></div><p>Yuklanmoqda...</p></div>'
  modal.style.display = "block"

  // Fetch movie details (you'll need to implement this endpoint)
  fetch(`/api/movie/${movieId}/`)
    .then((response) => response.json())
    .then((data) => {
      modalContent.innerHTML = `
                <div class="modal-hero" style="background-image: linear-gradient(rgba(0,0,0,0.4), rgba(0,0,0,0.7)), url('${data.backdrop}');">
                    <div class="modal-hero-content">
                        <h1>${data.title}</h1>
                        <div class="modal-info">
                            <span class="rating">⭐ ${data.rating}</span>
                            <span class="year">${data.release_year}</span>
                            <span class="duration">${data.duration} daqiqa</span>
                        </div>
                        <p class="modal-description">${data.description}</p>
                        <div class="modal-buttons">
                            <button class="play-btn" onclick="playMovie(${data.id})">
                                ▶️ Tomosha qilish
                            </button>
                            <button class="add-list" onclick="addToWatchlist(${data.id})">
                                ➕ Ro'yxatga qo'shish
                            </button>
                            <button class="like-btn" onclick="likeMovie(${data.id})">
                                ❤️ Like qo'yish
                            </button>
                        </div>
                    </div>
                </div>
                <div class="modal-details">
                    <div class="genres">
                        <h3>Janrlar:</h3>
                        <div class="genre-tags">
                            ${data.genres.map((genre) => `<span class="genre-tag">${genre}</span>`).join("")}
                        </div>
                    </div>
                    ${
                      data.similar_movies && data.similar_movies.length > 0
                        ? `
                        <div class="similar-movies">
                            <h3>O'xshash filmlar:</h3>
                            <div class="similar-grid">
                                ${data.similar_movies
                                  .map(
                                    (movie) => `
                                    <div class="similar-card" onclick="openMovie(${movie.id})">
                                        <img src="${movie.poster}" alt="${movie.title}">
                                        <h4>${movie.title}</h4>
                                        <p>⭐ ${movie.rating}</p>
                                    </div>
                                `,
                                  )
                                  .join("")}
                            </div>
                        </div>
                    `
                        : ""
                    }
                </div>
            `
    })
    .catch((error) => {
      modalContent.innerHTML = '<div class="error-message">Xatolik yuz berdi. Qaytadan urinib ko\'ring.</div>'
    })
}

// Close modal
document.addEventListener("DOMContentLoaded", () => {
  const modal = document.getElementById("movieModal")
  const closeBtn = document.querySelector(".close")

  if (closeBtn) {
    closeBtn.onclick = () => {
      modal.style.display = "none"
    }
  }

  window.onclick = (event) => {
    if (event.target == modal) {
      modal.style.display = "none"
    }
  }
})

// Movie/Series actions
function playMovie(movieId) {
  // Check if user is authenticated
  if (!isUserAuthenticated()) {
    showLoginModal()
    return
  }

  // Redirect to movie player
  window.location.href = `/movie/${movieId}/play/`
}

function playSeries(seriesId) {
  // Check if user is authenticated
  if (!isUserAuthenticated()) {
    showLoginModal()
    return
  }

  // Redirect to series player
  window.location.href = `/series/${seriesId}/play/`
}

function addToWatchlist(movieId) {
  if (!isUserAuthenticated()) {
    showLoginModal()
    return
  }

  fetch("/api/watchlist/add/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": getCookie("csrftoken"),
    },
    body: JSON.stringify({
      movie_id: movieId,
    }),
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.success) {
        showNotification("Film sevimlilar ro'yxatiga qo'shildi!", "success")
      } else {
        showNotification(data.message || "Xatolik yuz berdi!", "error")
      }
    })
    .catch(() => {
      showNotification("Xatolik yuz berdi!", "error")
    })
}

function addToSeriesWatchlist(seriesId) {
  if (!isUserAuthenticated()) {
    showLoginModal()
    return
  }

  fetch("/api/series-watchlist/add/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": getCookie("csrftoken"),
    },
    body: JSON.stringify({
      series_id: seriesId,
    }),
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.success) {
        showNotification("Serial sevimlilar ro'yxatiga qo'shildi!", "success")
      } else {
        showNotification(data.message || "Xatolik yuz berdi!", "error")
      }
    })
    .catch(() => {
      showNotification("Xatolik yuz berdi!", "error")
    })
}

function likeMovie(movieId) {
  if (!isUserAuthenticated()) {
    showLoginModal()
    return
  }

  fetch("/api/movie/like/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": getCookie("csrftoken"),
    },
    body: JSON.stringify({
      movie_id: movieId,
    }),
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.success) {
        showNotification("Filmga like qo'yildi!", "success")
      } else {
        showNotification(data.message || "Xatolik yuz berdi!", "error")
      }
    })
    .catch(() => {
      showNotification("Xatolik yuz berdi!", "error")
    })
}

function likeSeries(seriesId) {
  if (!isUserAuthenticated()) {
    showLoginModal()
    return
  }

  fetch("/api/series/like/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": getCookie("csrftoken"),
    },
    body: JSON.stringify({
      series_id: seriesId,
    }),
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.success) {
        showNotification("Serialga like qo'yildi!", "success")
      } else {
        showNotification(data.message || "Xatolik yuz berdi!", "error")
      }
    })
    .catch(() => {
      showNotification("Xatolik yuz berdi!", "error")
    })
}

// Watchlist management
function removeFromWatchlist(movieId) {
  if (confirm("Bu filmni sevimlilar ro'yxatidan o'chirmoqchimisiz?")) {
    fetch("/api/watchlist/remove/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken"),
      },
      body: JSON.stringify({
        movie_id: movieId,
      }),
    })
      .then((response) => response.json())
      .then((data) => {
        if (data.success) {
          location.reload()
        } else {
          alert("Xatolik yuz berdi!")
        }
      })
  }
}

function removeFromSeriesWatchlist(seriesId) {
  if (confirm("Bu serialni sevimlilar ro'yxatidan o'chirmoqchimisiz?")) {
    fetch("/api/series-watchlist/remove/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken"),
      },
      body: JSON.stringify({
        series_id: seriesId,
      }),
    })
      .then((response) => response.json())
      .then((data) => {
        if (data.success) {
          location.reload()
        } else {
          alert("Xatolik yuz berdi!")
        }
      })
  }
}

// Comment management
function editComment(commentId) {
  const commentItem = document.querySelector(`[data-comment-id="${commentId}"]`)
  const contentElement = commentItem.querySelector(".comment-content p")
  const currentContent = contentElement.textContent

  const newContent = prompt("Sharhni tahrirlang:", currentContent)
  if (newContent && newContent !== currentContent) {
    fetch(`/edit-comment/${commentId}/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
        "X-CSRFToken": getCookie("csrftoken"),
      },
      body: `content=${encodeURIComponent(newContent)}`,
    }).then((response) => {
      if (response.ok) {
        location.reload()
      } else {
        alert("Xatolik yuz berdi!")
      }
    })
  }
}

function deleteComment(commentId) {
  if (confirm("Bu sharhni o'chirmoqchimisiz?")) {
    fetch(`/delete-comment/${commentId}/`, {
      method: "POST",
      headers: {
        "X-CSRFToken": getCookie("csrftoken"),
      },
    }).then((response) => {
      if (response.ok) {
        location.reload()
      } else {
        alert("Xatolik yuz berdi!")
      }
    })
  }
}

// Enhanced search with suggestions
function initializeSearch() {
  const searchForm = document.querySelector(".search-form")
  const searchInput = document.querySelector(".search-box input")

  if (searchForm && searchInput) {
    searchForm.addEventListener("submit", (e) => {
      const query = searchInput.value.trim()
      if (!query) {
        e.preventDefault()
        showNotification("Qidiruv so'zini kiriting!", "warning")
      }
    })

    // Search suggestions (optional)
    let searchTimeout
    searchInput.addEventListener("input", () => {
      clearTimeout(searchTimeout)
      searchTimeout = setTimeout(() => {
        const query = searchInput.value.trim()
        if (query.length > 2) {
          // Implement search suggestions
          fetchSearchSuggestions(query)
        }
      }, 300)
    })
  }
}

function fetchSearchSuggestions(query) {
  fetch(`/api/search-suggestions/?q=${encodeURIComponent(query)}`)
    .then((response) => response.json())
    .then((data) => {
      // Implement suggestions dropdown
      showSearchSuggestions(data)
    })
    .catch(() => {
      // Handle error silently
    })
}

function showSearchSuggestions(suggestions) {
  // Implementation for search suggestions dropdown
  console.log("Search suggestions:", suggestions)
}

// Profile tabs functionality
function showTab(tabName) {
  // Hide all tabs
  document.querySelectorAll(".tab-content").forEach((tab) => {
    tab.classList.remove("active")
  })

  // Remove active class from all buttons
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.classList.remove("active")
  })

  // Show selected tab
  document.getElementById(tabName + "-tab").classList.add("active")

  // Add active class to clicked button
  event.target.classList.add("active")
}

// Notification system
function showNotification(message, type = "info") {
  const notification = document.createElement("div")
  notification.className = `message message-${type}`

  const icon = getNotificationIcon(type)

  notification.innerHTML = `
    <div class="message-content">
      <i class="${icon}"></i>
      <span>${message}</span>
    </div>
    <button class="message-close">
      <i class="fas fa-times"></i>
    </button>
  `

  const container = document.querySelector(".messages-container") || createMessagesContainer()
  container.appendChild(notification)

  // Auto remove after 5 seconds
  setTimeout(() => {
    removeNotification(notification)
  }, 5000)

  // Manual close
  notification.querySelector(".message-close").addEventListener("click", () => {
    removeNotification(notification)
  })
}

function getNotificationIcon(type) {
  const icons = {
    success: "fas fa-check-circle",
    error: "fas fa-exclamation-circle",
    warning: "fas fa-exclamation-triangle",
    info: "fas fa-info-circle",
  }
  return icons[type] || icons.info
}

function createMessagesContainer() {
  const container = document.createElement("div")
  container.className = "messages-container"
  document.body.appendChild(container)
  return container
}

function removeNotification(notification) {
  notification.style.animation = "slideInRight 0.3s ease reverse"
  setTimeout(() => {
    if (notification.parentNode) {
      notification.parentNode.removeChild(notification)
    }
  }, 300)
}

// Initialize messages
function initializeMessages() {
  const messages = document.querySelectorAll(".message")
  messages.forEach((message) => {
    const closeBtn = message.querySelector(".message-close")

    // Auto hide after 5 seconds
    setTimeout(() => {
      removeNotification(message)
    }, 5000)

    // Manual close
    if (closeBtn) {
      closeBtn.addEventListener("click", () => {
        removeNotification(message)
      })
    }
  })
}

// Lazy loading for images
function initializeLazyLoading() {
  const images = document.querySelectorAll('img[loading="lazy"]')

  if ("IntersectionObserver" in window) {
    const imageObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          const img = entry.target
          img.src = img.dataset.src || img.src
          img.classList.remove("lazy")
          imageObserver.unobserve(img)
        }
      })
    })

    images.forEach((img) => imageObserver.observe(img))
  }
}

// Device management
function manageDevices() {
  fetch("/api/user-devices/")
    .then((response) => response.json())
    .then((data) => {
      showDeviceModal(data.devices)
    })
}

function showDeviceModal(devices) {
  const modal = document.createElement("div")
  modal.className = "modal"
  modal.innerHTML = `
        <div class="modal-content">
            <span class="close">&times;</span>
            <h2><i class="fas fa-devices"></i> Faol qurilmalar</h2>
            <div class="devices-list">
                ${devices
                  .map(
                    (device) => `
                    <div class="device-item">
                        <div class="device-info">
                            <h4>${device.device_info}</h4>
                            <p>IP: ${device.ip_address}</p>
                            <p>Faol: ${device.created_at}</p>
                        </div>
                        <button class="remove-device-btn" onclick="removeDevice('${device.session_key}')">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                `,
                  )
                  .join("")}
            </div>
        </div>
    `
  document.body.appendChild(modal)
  modal.style.display = "block"

  modal.querySelector(".close").onclick = () => {
    modal.remove()
  }
}

function removeDevice(sessionKey) {
  if (confirm("Bu qurilmani o'chirmoqchimisiz?")) {
    fetch("/api/remove-device/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken"),
      },
      body: JSON.stringify({
        session_key: sessionKey,
      }),
    })
      .then((response) => response.json())
      .then((data) => {
        if (data.success) {
          location.reload()
        }
      })
  }
}

// Promo code validation
function validatePromoCode(input) {
  const code = input.value.trim().toUpperCase()
  const feedback = input.parentElement.querySelector(".promo-feedback") || document.createElement("div")

  if (!input.parentElement.querySelector(".promo-feedback")) {
    feedback.className = "promo-feedback"
    input.parentElement.appendChild(feedback)
  }

  if (code.length > 3) {
    fetch("/api/validate-promo/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken"),
      },
      body: JSON.stringify({
        code: code,
      }),
    })
      .then((response) => response.json())
      .then((data) => {
        if (data.valid) {
          feedback.innerHTML = `<i class="fas fa-check"></i> ${data.discount}% chegirma!`
          feedback.className = "promo-feedback valid"
        } else {
          feedback.innerHTML = `<i class="fas fa-times"></i> ${data.message}`
          feedback.className = "promo-feedback invalid"
        }
      })
  } else {
    feedback.innerHTML = ""
  }
}

// Video player enhancements
function initVideoPlayer(videoElement) {
  if (!videoElement) return

  // Custom controls
  const controls = document.createElement("div")
  controls.className = "custom-video-controls"
  controls.innerHTML = `
        <div class="video-progress">
            <div class="progress-bar">
                <div class="progress-filled"></div>
            </div>
        </div>
        <div class="video-controls-bottom">
            <button class="play-pause-btn"><i class="fas fa-play"></i></button>
            <span class="time-display">0:00 / 0:00</span>
            <div class="volume-control">
                <button class="volume-btn"><i class="fas fa-volume-up"></i></button>
                <input type="range" class="volume-slider" min="0" max="1" step="0.1" value="1">
            </div>
            <button class="fullscreen-btn"><i class="fas fa-expand"></i></button>
        </div>
    `

  videoElement.parentElement.appendChild(controls)

  // Video player logic
  setupVideoControls(videoElement, controls)
}

function setupVideoControls(video, controls) {
  const playPauseBtn = controls.querySelector(".play-pause-btn")
  const progressBar = controls.querySelector(".progress-filled")
  const timeDisplay = controls.querySelector(".time-display")
  const volumeSlider = controls.querySelector(".volume-slider")
  const fullscreenBtn = controls.querySelector(".fullscreen-btn")

  // Play/Pause
  playPauseBtn.addEventListener("click", () => {
    if (video.paused) {
      video.play()
      playPauseBtn.innerHTML = '<i class="fas fa-pause"></i>'
    } else {
      video.pause()
      playPauseBtn.innerHTML = '<i class="fas fa-play"></i>'
    }
  })

  // Progress update
  video.addEventListener("timeupdate", () => {
    const progress = (video.currentTime / video.duration) * 100
    progressBar.style.width = progress + "%"

    const current = formatTime(video.currentTime)
    const duration = formatTime(video.duration)
    timeDisplay.textContent = `${current} / ${duration}`
  })

  // Volume control
  volumeSlider.addEventListener("input", () => {
    video.volume = volumeSlider.value
  })

  // Fullscreen
  fullscreenBtn.addEventListener("click", () => {
    if (video.requestFullscreen) {
      video.requestFullscreen()
    }
  })
}

function formatTime(seconds) {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins}:${secs.toString().padStart(2, "0")}`
}

// Keyboard shortcuts
document.addEventListener("keydown", (e) => {
  // ESC to close modals
  if (e.key === "Escape") {
    closeModal()
  }

  // Space to play/pause video
  if (e.key === " " && e.target.tagName !== "INPUT" && e.target.tagName !== "TEXTAREA") {
    e.preventDefault()
    const video = document.querySelector("video")
    if (video) {
      if (video.paused) {
        video.play()
      } else {
        video.pause()
      }
    }
  }

  // Arrow keys for carousel navigation
  if (e.key === "ArrowLeft") {
    const carousel = document.getElementById("heroCarousel")
    if (carousel && document.activeElement === document.body) {
      e.preventDefault()
      prevSlide()
    }
  }

  if (e.key === "ArrowRight") {
    const carousel = document.getElementById("heroCarousel")
    if (carousel && document.activeElement === document.body) {
      e.preventDefault()
      nextSlide()
    }
  }
})

// Performance optimizations
function optimizePerformance() {
  // Debounce scroll events
  let scrollTimeout
  const originalScrollHandler = window.onscroll

  window.onscroll = () => {
    clearTimeout(scrollTimeout)
    scrollTimeout = setTimeout(() => {
      if (originalScrollHandler) {
        originalScrollHandler()
      }
    }, 16) // ~60fps
  }

  // Preload critical images
  const criticalImages = document.querySelectorAll(".carousel-slide img, .content-card img")
  criticalImages.forEach((img, index) => {
    if (index < 5) {
      // Preload first 5 images
      const link = document.createElement("link")
      link.rel = "preload"
      link.as = "image"
      link.href = img.src || img.dataset.src
      document.head.appendChild(link)
    }
  })
}

// Analytics and tracking
function trackEvent(eventName, eventData = {}) {
  // Implement analytics tracking
  console.log("Event tracked:", eventName, eventData)

  // Example: Google Analytics
  if (typeof window.gtag !== "undefined") {
    window.gtag("event", eventName, eventData)
  }
}

// Track user interactions
document.addEventListener("click", (e) => {
  const target = e.target.closest("[data-track]")
  if (target) {
    const eventName = target.dataset.track
    const eventData = {
      element: target.tagName.toLowerCase(),
      text: target.textContent.trim(),
      url: target.href || window.location.href,
    }
    trackEvent(eventName, eventData)
  }
})

// Error handling
window.addEventListener("error", (e) => {
  console.error("JavaScript error:", e.error)
  // Report to error tracking service
})

window.addEventListener("unhandledrejection", (e) => {
  console.error("Unhandled promise rejection:", e.reason)
  // Report to error tracking service
})

// Add CSS animations
const style = document.createElement("style")
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
    
    @keyframes slideInRight {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    .loading-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 3rem;
        color: #b3b3b3;
    }
    
    .error-message {
        text-align: center;
        padding: 3rem;
        color: #f44336;
        font-size: 1.1rem;
    }
    
    .modal-hero {
        height: 400px;
        background-size: cover;
        background-position: center;
        display: flex;
        align-items: end;
        padding: 2rem;
        border-radius: 8px 8px 0 0;
    }
    
    .modal-hero-content h1 {
        font-size: 2.5rem;
        margin-bottom: 1rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.8);
    }
    
    .modal-info {
        display: flex;
        gap: 1rem;
        margin-bottom: 1rem;
        font-size: 1rem;
    }
    
    .modal-info span {
        background: rgba(0,0,0,0.7);
        padding: 0.3rem 0.8rem;
        border-radius: 4px;
    }
    
    .modal-description {
        font-size: 1.1rem;
        line-height: 1.6;
        margin-bottom: 2rem;
        color: #e5e5e5;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.8);
    }
    
    .modal-buttons {
        display: flex;
        gap: 1rem;
    }
    
    .modal-details {
        padding: 2rem;
    }
    
    .genres h3, .similar-movies h3 {
        margin-bottom: 1rem;
        color: #e5e5e5;
    }
    
    .genre-tags {
        display: flex;
        gap: 0.5rem;
        flex-wrap: wrap;
        margin-bottom: 2rem;
    }
    
    .genre-tag {
        background: #333;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.9rem;
        color: #e5e5e5;
    }
    
    .similar-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
        gap: 1rem;
    }
    
    .similar-card {
        cursor: pointer;
        transition: transform 0.3s ease;
        text-align: center;
    }
    
    .similar-card:hover {
        transform: scale(1.05);
    }
    
    .similar-card img {
        width: 100%;
        height: 180px;
        object-fit: cover;
        border-radius: 4px;
        margin-bottom: 0.5rem;
    }
    
    .similar-card h4 {
        font-size: 0.9rem;
        margin-bottom: 0.3rem;
    }
    
    .similar-card p {
        font-size: 0.8rem;
        color: #b3b3b3;
    }
    
    .modal {
        display: none;
        position: fixed;
        z-index: 1;
        left: 0;
        top: 0;
        width: 100%;
        height: 100%;
        overflow: auto;
        background-color: rgba(0,0,0,0.4);
    }
    
    .modal-content {
        background-color: #fefefe;
        margin: 15% auto;
        padding: 20px;
        border: 1px solid #888;
        width: 80%;
        max-width: 500px;
        border-radius: 8px;
    }
    
    .close {
        color: #aaa;
        float: right;
        font-size: 28px;
        font-weight: bold;
    }
    
    .close:hover,
    .close:focus {
        color: black;
        text-decoration: none;
        cursor: pointer;
    }
    
    .custom-video-controls {
        position: absolute;
        bottom: 0;
        left: 0;
        width: 100%;
        background: rgba(0,0,0,0.7);
        color: white;
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 1rem;
    }
    
    .video-progress {
        flex: 1;
        margin-right: 1rem;
    }
    
    .progress-bar {
        width: 100%;
        height: 5px;
        background: #ddd;
        border-radius: 5px;
        overflow: hidden;
    }
    
    .progress-filled {
        height: 100%;
        width: 0;
        background: #4CAF50;
        transition: width 0.2s ease;
    }
    
    .video-controls-bottom {
        display: flex;
        align-items: center;
    }
    
    .play-pause-btn,
    .fullscreen-btn,
    .volume-btn {
        background: none;
        border: none;
        color: white;
        font-size: 1.5rem;
        cursor: pointer;
        margin-right: 1rem;
    }
    
    .volume-control {
        display: flex;
        align-items: center;
        margin-right: 1rem;
    }
    
    .volume-slider {
        width: 100px;
        margin-left: 0.5rem;
    }
    
    .devices-list {
        display: flex;
        flex-direction: column;
    }
    
    .device-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.5rem;
        border-bottom: 1px solid #ddd;
    }
    
    .device-info {
        flex: 1;
    }
    
    .remove-device-btn {
        background: none;
        border: none;
        color: red;
        font-size: 1.2rem;
        cursor: pointer;
    }
    
    .promo-feedback {
        margin-top: 0.5rem;
        font-size: 0.9rem;
    }
    
    .promo-feedback.valid {
        color: green;
    }
    
    .promo-feedback.invalid {
        color: red;
    }
    
    .message {
        position: fixed;
        top: 100px;
        right: 20px;
        background: #2196F3;
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 4px;
        z-index: 3000;
        animation: slideIn 0.3s ease;
    }
    
    .message-success {
        background: #4CAF50;
    }
    
    .message-error {
        background: #f44336;
    }
    
    .message-warning {
        background: #FFEB3B;
    }
    
    .message-info {
        background: #2196F3;
    }
    
    .message-content {
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .message-close {
        background: none;
        border: none;
        color: white;
        font-size: 1.5rem;
        cursor: pointer;
    }
    
    .messages-container {
        position: fixed;
        top: 100px;
        right: 20px;
        z-index: 3000;
    }
    
    .auth-modal {
        display: none;
        position: fixed;
        z-index: 2;
        left: 0;
        top: 0;
        width: 100%;
        height: 100%;
        overflow: auto;
        background-color: rgba(0,0,0,0.4);
    }
    
    .auth-modal .modal-content {
        background-color: #fefefe;
        margin: 15% auto;
        padding: 20px;
        border: 1px solid #888;
        width: 80%;
        max-width: 500px;
        border-radius: 8px;
    }
    
    .auth-modal .modal-actions {
        display: flex;
        justify-content: space-between;
        margin-top: 1rem;
    }
    
    .auth-modal .btn {
        padding: 0.5rem 1rem;
        border-radius: 4px;
        cursor: pointer;
    }
    
    .auth-modal .btn-primary {
        background-color: #4CAF50;
        color: white;
    }
    
    .auth-modal .btn-secondary {
        background-color: #2196F3;
        color: white;
    }
    
    .auth-modal .btn-text {
        background-color: transparent;
        color: #4CAF50;
    }
`
document.head.appendChild(style)
