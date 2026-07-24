// CineMatch AI - Frontend Application Logic

document.addEventListener('DOMContentLoaded', () => {
    // App State
    const state = {
        activeTab: 'recommendations',
        currentMode: 'hybrid',
        alphaWeight: 0.5,
        selectedGenre: 'All',
        selectedMovieForRating: null,
        tempRatingValue: 0.0,
        userRatings: {}
    };

    // DOM Elements
    const elements = {
        navItems: document.querySelectorAll('.nav-item'),
        tabContents: document.querySelectorAll('.tab-content'),
        algoModeSelect: document.getElementById('algo-mode'),
        alphaWeightInput: document.getElementById('alpha-weight'),
        alphaValDisplay: document.getElementById('alpha-val-display'),
        alphaSliderGroup: document.getElementById('alpha-slider-group'),
        genreChipsContainer: document.getElementById('genre-chips-container'),
        recommendationsGrid: document.getElementById('recommendations-grid'),
        browseGrid: document.getElementById('browse-grid'),
        myRatingsGrid: document.getElementById('my-ratings-grid'),
        userRatingCountBadge: document.getElementById('user-rating-count'),
        userRatingStatus: document.getElementById('user-rating-status'),
        searchInput: document.getElementById('search-input'),
        searchDropdown: document.getElementById('search-dropdown'),
        btnRefreshRecs: document.getElementById('btn-refresh-recs'),
        feedEngineBadge: document.getElementById('feed-engine-badge'),
        ratingModal: document.getElementById('rating-modal'),
        modalCloseBtn: document.getElementById('modal-close-btn'),
        modalMoviePoster: document.getElementById('modal-movie-poster'),
        modalMovieTitle: document.getElementById('modal-movie-title'),
        modalMovieGenres: document.getElementById('modal-movie-genres'),
        starRatingInput: document.getElementById('star-rating-input'),
        ratingNumLabel: document.getElementById('rating-num-label'),
        btnSaveRating: document.getElementById('btn-save-rating'),
        btnRemoveRating: document.getElementById('btn-remove-rating'),
        toastNotification: document.getElementById('toast-notification'),
        toastMessage: document.getElementById('toast-message'),
        // Metrics DOM
        metricRmse: document.getElementById('metric-rmse'),
        metricMae: document.getElementById('metric-mae'),
        metricPrecision: document.getElementById('metric-precision'),
        metricCoverage: document.getElementById('metric-coverage')
    };

    // Initialize App
    init();

    async function init() {
        setupEventListeners();
        await loadGenres();
        await loadUserRatings();
        await loadRecommendations();
        await loadCatalog();
        await loadMetrics();
    }

    function setupEventListeners() {
        // Tab Switching
        elements.navItems.forEach(item => {
            item.addEventListener('click', () => {
                const targetTab = item.getAttribute('data-tab');
                switchTab(targetTab);
            });
        });

        // Mode Select & Alpha Slider
        elements.algoModeSelect.addEventListener('change', (e) => {
            state.currentMode = e.target.value;
            elements.alphaSliderGroup.style.display = (state.currentMode === 'hybrid') ? 'block' : 'none';
            elements.feedEngineBadge.textContent = getEngineBadgeText(state.currentMode);
            loadRecommendations();
        });

        elements.alphaWeightInput.addEventListener('input', (e) => {
            state.alphaWeight = parseFloat(e.target.value);
            const collabPct = Math.round(state.alphaWeight * 100);
            const contentPct = 100 - collabPct;
            elements.alphaValDisplay.textContent = `${collabPct}% Collab / ${contentPct}% Content`;
        });

        elements.alphaWeightInput.addEventListener('change', () => {
            if (state.currentMode === 'hybrid') {
                loadRecommendations();
            }
        });

        // Search Input with Debounce
        let searchTimer;
        elements.searchInput.addEventListener('input', (e) => {
            clearTimeout(searchTimer);
            const q = e.target.value.trim();
            if (q.length >= 2) {
                searchTimer = setTimeout(() => handleSearch(q), 250);
            } else {
                elements.searchDropdown.classList.add('hidden');
            }
        });

        document.addEventListener('click', (e) => {
            if (!elements.searchInput.contains(e.target) && !elements.searchDropdown.contains(e.target)) {
                elements.searchDropdown.classList.add('hidden');
            }
        });

        elements.btnRefreshRecs.addEventListener('click', () => loadRecommendations());

        // Star Rating Modal Picker
        const stars = elements.starRatingInput.querySelectorAll('i');
        stars.forEach(star => {
            star.addEventListener('mouseover', () => {
                const val = parseInt(star.getAttribute('data-value'));
                highlightStars(val);
            });

            star.addEventListener('click', () => {
                state.tempRatingValue = parseFloat(star.getAttribute('data-value'));
                highlightStars(state.tempRatingValue);
                elements.ratingNumLabel.textContent = `${state.tempRatingValue.toFixed(1)} Stars`;
            });
        });

        elements.starRatingInput.addEventListener('mouseleave', () => {
            highlightStars(state.tempRatingValue);
        });

        elements.modalCloseBtn.addEventListener('click', closeModal);
        elements.btnSaveRating.addEventListener('click', saveRating);
        elements.btnRemoveRating.addEventListener('click', removeRating);
    }

    function switchTab(tabId) {
        state.activeTab = tabId;
        elements.navItems.forEach(item => {
            item.classList.toggle('active', item.getAttribute('data-tab') === tabId);
        });
        elements.tabContents.forEach(tab => {
            tab.classList.toggle('active', tab.id === `tab-${tabId}`);
        });

        if (tabId === 'recommendations') loadRecommendations();
        if (tabId === 'browse') loadCatalog();
        if (tabId === 'my-ratings') renderMyRatings();
        if (tabId === 'analytics') loadMetrics();
    }

    async function loadGenres() {
        try {
            const res = await fetch('/api/genres');
            const data = await res.json();
            if (data.status === 'success') {
                elements.genreChipsContainer.innerHTML = '';
                data.genres.forEach(g => {
                    const chip = document.createElement('button');
                    chip.className = `chip ${g === state.selectedGenre ? 'active' : ''}`;
                    chip.textContent = g;
                    chip.setAttribute('data-genre', g);
                    chip.addEventListener('click', () => {
                        document.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
                        chip.classList.add('active');
                        state.selectedGenre = g;
                        loadRecommendations();
                        if (state.activeTab === 'browse') loadCatalog();
                    });
                    elements.genreChipsContainer.appendChild(chip);
                });
            }
        } catch (e) {
            console.error('Error loading genres:', e);
        }
    }

    async function loadUserRatings() {
        try {
            const res = await fetch('/api/ratings');
            const data = await res.json();
            if (data.status === 'success') {
                state.userRatings = {};
                data.data.forEach(m => {
                    state.userRatings[m.movieId] = m.user_rating;
                });
                updateUserRatingStatus(data.count);
            }
        } catch (e) {
            console.error('Error fetching user ratings:', e);
        }
    }

    function updateUserRatingStatus(count) {
        elements.userRatingCountBadge.textContent = count;
        if (count === 0) {
            elements.userRatingStatus.textContent = 'Rate movies to train AI picks';
        } else {
            elements.userRatingStatus.textContent = `${count} movie(s) rated`;
        }
    }

    async function loadRecommendations() {
        elements.recommendationsGrid.innerHTML = `
            <div class="loading-spinner">
                <div class="spinner"></div>
                <p>Computing recommendations via ${state.currentMode} algorithm...</p>
            </div>
        `;

        try {
            const url = `/api/recommend?mode=${state.currentMode}&alpha=${state.alphaWeight}&genre=${encodeURIComponent(state.selectedGenre)}&limit=12`;
            const res = await fetch(url);
            const data = await res.json();

            if (data.status === 'success') {
                renderMoviesGrid(data.recommendations, elements.recommendationsGrid, true);
            }
        } catch (e) {
            elements.recommendationsGrid.innerHTML = `<p class="error-msg">Failed to load recommendations.</p>`;
        }
    }

    async function loadCatalog() {
        try {
            const url = `/api/movies?genre=${encodeURIComponent(state.selectedGenre)}&limit=24`;
            const res = await fetch(url);
            const data = await res.json();
            if (data.status === 'success') {
                renderMoviesGrid(data.data, elements.browseGrid, false);
            }
        } catch (e) {
            console.error('Error loading catalog:', e);
        }
    }

    async function renderMyRatings() {
        elements.myRatingsGrid.innerHTML = `
            <div class="loading-spinner"><div class="spinner"></div></div>
        `;
        try {
            const res = await fetch('/api/ratings');
            const data = await res.json();
            if (data.status === 'success') {
                if (data.data.length === 0) {
                    elements.myRatingsGrid.innerHTML = `
                        <div class="loading-spinner">
                            <i class="fa-solid fa-star-half-stroke" style="font-size:32px; color:var(--text-muted); margin-bottom:12px;"></i>
                            <p>You haven't rated any movies yet. Browse catalog to get started!</p>
                        </div>
                    `;
                } else {
                    renderMoviesGrid(data.data, elements.myRatingsGrid, false);
                }
            }
        } catch (e) {
            console.error('Error loading user rated movies:', e);
        }
    }

    async function loadMetrics() {
        try {
            const res = await fetch('/api/metrics');
            const data = await res.json();
            if (data.status === 'success') {
                const m = data.metrics;
                elements.metricRmse.textContent = m.rmse;
                elements.metricMae.textContent = m.mae;
                elements.metricPrecision.textContent = `${Math.round(m.precision_at_k * 100)}%`;
                elements.metricCoverage.textContent = m.coverage;
            }
        } catch (e) {
            console.error('Error loading metrics:', e);
        }
    }

    function renderMoviesGrid(movies, targetContainer, showMatchScore = true) {
        targetContainer.innerHTML = '';
        if (movies.length === 0) {
            targetContainer.innerHTML = `<p class="empty-msg" style="grid-column:1/-1; text-align:center; padding:40px; color:var(--text-muted);">No movies found matching criteria.</p>`;
            return;
        }

        movies.forEach(movie => {
            const card = document.createElement('div');
            card.className = 'movie-card';

            const userRating = state.userRatings[movie.movieId] || movie.user_rating;
            const matchScore = movie.score ? Math.round(movie.score * 100) : null;
            const genresArr = movie.genres ? movie.genres.split('|').slice(0, 3) : [];

            card.innerHTML = `
                <div class="card-poster-wrapper">
                    <img src="${movie.poster || 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=400&q=80'}" alt="${movie.title}" class="card-poster" loading="lazy">
                    ${showMatchScore && matchScore ? `<span class="match-badge">${matchScore}% Match</span>` : ''}
                    ${userRating ? `<span class="user-rating-badge">★ ${userRating.toFixed(1)}</span>` : ''}
                </div>
                <div class="card-content">
                    <h3 class="movie-title" title="${movie.title}">${movie.title}</h3>
                    <div class="movie-meta">
                        <span>${movie.year || '2000'}</span> • <span>★ ${movie.vote_average || '4.0'} (${movie.vote_count || 0})</span>
                    </div>
                    <div class="genre-tags">
                        ${genresArr.map(g => `<span class="genre-tag">${g}</span>`).join('')}
                    </div>
                    ${movie.explanation ? `<div class="explanation-box">💡 ${movie.explanation}</div>` : ''}
                    <div class="card-actions">
                        <button class="btn-card-rate" data-id="${movie.movieId}">
                            ${userRating ? '★ Update Rating' : '⭐ Rate Movie'}
                        </button>
                    </div>
                </div>
            `;

            card.querySelector('.btn-card-rate').addEventListener('click', () => {
                openRatingModal(movie);
            });

            targetContainer.appendChild(card);
        });
    }

    async function handleSearch(query) {
        try {
            const res = await fetch(`/api/movies?query=${encodeURIComponent(query)}&limit=6`);
            const data = await res.json();
            if (data.status === 'success') {
                elements.searchDropdown.innerHTML = '';
                if (data.data.length === 0) {
                    elements.searchDropdown.innerHTML = `<div class="search-item"><p>No movies found.</p></div>`;
                } else {
                    data.data.forEach(m => {
                        const item = document.createElement('div');
                        item.className = 'search-item';
                        item.innerHTML = `
                            <img src="${m.poster}" alt="${m.title}">
                            <div class="search-item-info">
                                <h6>${m.title}</h6>
                                <p>${m.genres}</p>
                            </div>
                        `;
                        item.addEventListener('click', () => {
                            elements.searchDropdown.classList.add('hidden');
                            elements.searchInput.value = '';
                            openRatingModal(m);
                        });
                        elements.searchDropdown.appendChild(item);
                    });
                }
                elements.searchDropdown.classList.remove('hidden');
            }
        } catch (e) {
            console.error('Search error:', e);
        }
    }

    function openRatingModal(movie) {
        state.selectedMovieForRating = movie;
        const currentRating = state.userRatings[movie.movieId] || 0.0;
        state.tempRatingValue = currentRating;

        elements.modalMoviePoster.src = movie.poster;
        elements.modalMovieTitle.textContent = movie.title;
        elements.modalMovieGenres.textContent = movie.genres;
        elements.ratingNumLabel.textContent = currentRating > 0 ? `${currentRating.toFixed(1)} Stars` : 'Select stars (1-5)';

        highlightStars(currentRating);

        if (currentRating > 0) {
            elements.btnRemoveRating.classList.remove('hidden');
        } else {
            elements.btnRemoveRating.classList.add('hidden');
        }

        elements.ratingModal.classList.remove('hidden');
    }

    function closeModal() {
        elements.ratingModal.classList.add('hidden');
    }

    function highlightStars(val) {
        const stars = elements.starRatingInput.querySelectorAll('i');
        stars.forEach(s => {
            const sVal = parseInt(s.getAttribute('data-value'));
            if (sVal <= val) {
                s.className = 'fa-star fa-solid';
            } else {
                s.className = 'fa-star fa-regular';
            }
        });
    }

    async function saveRating() {
        if (!state.selectedMovieForRating || state.tempRatingValue <= 0) {
            showToast('Please select a star rating first');
            return;
        }

        try {
            const res = await fetch('/api/rate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    movieId: state.selectedMovieForRating.movieId,
                    rating: state.tempRatingValue
                })
            });
            const data = await res.json();
            if (data.status === 'success') {
                state.userRatings[state.selectedMovieForRating.movieId] = state.tempRatingValue;
                updateUserRatingStatus(data.rated_count);
                closeModal();
                showToast(`Saved rating for "${state.selectedMovieForRating.title}"`);
                
                // Recalculate recommendations immediately
                loadRecommendations();
                if (state.activeTab === 'my-ratings') renderMyRatings();
            }
        } catch (e) {
            showToast('Failed to save rating');
        }
    }

    async function removeRating() {
        if (!state.selectedMovieForRating) return;
        try {
            const res = await fetch('/api/unrate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ movieId: state.selectedMovieForRating.movieId })
            });
            const data = await res.json();
            if (data.status === 'success') {
                delete state.userRatings[state.selectedMovieForRating.movieId];
                updateUserRatingStatus(data.rated_count);
                closeModal();
                showToast('Rating removed.');
                loadRecommendations();
                if (state.activeTab === 'my-ratings') renderMyRatings();
            }
        } catch (e) {
            showToast('Failed to remove rating');
        }
    }

    function showToast(msg) {
        elements.toastMessage.textContent = msg;
        elements.toastNotification.classList.remove('hidden');
        setTimeout(() => {
            elements.toastNotification.classList.add('hidden');
        }, 3000);
    }

    function getEngineBadgeText(mode) {
        switch (mode) {
            case 'hybrid': return '✨ Hybrid Ensemble (SVD + TF-IDF)';
            case 'content': return '🏷️ Content-Based (TF-IDF Similarity)';
            case 'collaborative': return '👥 Collaborative Filtering (SVD Matrix)';
            case 'popular': return '🔥 Community Top Rated';
            default: return 'Hybrid Algorithm';
        }
    }
});
