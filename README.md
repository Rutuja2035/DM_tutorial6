# 🎬 CineMatch AI - Movie Recommendation System

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![Flask](https://img.shields.io/badge/Backend-Flask-green?logo=flask)
![Scikit-Learn](https://img.shields.io/badge/ML-Scikit--Learn-orange?logo=scikit-learn)
![Dataset](https://img.shields.io/badge/Dataset-MovieLens%20100K-purple)
![License](https://img.shields.io/badge/License-MIT-brightgreen)

An end-to-end, interactive **Movie Recommendation System** built using canonical **MovieLens user rating data**. The system combines **Matrix Factorization (SVD)** and **Item-Item Collaborative Filtering** with **TF-IDF Content-Based Filtering** into a dynamic **Hybrid Ensemble Engine**, served via a Flask RESTful API and a modern web interface.

---

## 🌟 Key Features

- 👥 **Collaborative Filtering Engine**: Uses Singular Value Decomposition (SVD) and Item-Item Cosine Similarity to identify rating patterns among users.
- 🏷️ **Content-Based Engine**: Computes TF-IDF vectorization on movie genres and metadata to recommend items similar to user preference.
- ✨ **Hybrid Ensemble Engine**: Dynamically blends collaborative and content-based scores using a configurable alpha weight (`α · Collab + (1-α) · Content`).
- ⚡ **Real-Time Live Rating Recalculation**: Users can rate movies directly in the Web UI to instantly view updated recommendations.
- ❄️ **Cold-Start Fallback**: Uses Bayesian weighted community average ratings for new users without rating history.
- 📊 **Model Evaluation & Metrics**: Computes RMSE, MAE, Precision@K, and Catalog Coverage in real-time.
- 🚀 **GitHub Ready**: Modular architecture, clear separation of backend logic and web assets, automated dataset fetcher, zero external dependency fallback.

---

## 🏗️ Project Architecture

```
DM_tutorial6/
├── README.md                  # Comprehensive GitHub documentation & usage guide
├── requirements.txt           # Python package dependencies
├── .gitignore                 # GitHub ignore rules
├── app.py                     # Flask RESTful API server & routing
├── data/
│   ├── download_dataset.py    # Automated MovieLens dataset downloader with fallback
│   ├── movies_seed.csv        # Pre-bundled offline seed movie metadata
│   └── ratings_seed.csv       # Pre-bundled offline seed rating records
├── engine/
│   ├── __init__.py
│   ├── data_loader.py         # Data preprocessing, sparse matrices & TF-IDF vectorization
│   ├── content_based.py       # Content-based engine (TF-IDF + Cosine Similarity)
│   ├── collaborative.py       # Collaborative filtering engine (SVD & Item-Item)
│   ├── hybrid.py              # Ensemble hybrid engine & explainability generator
│   └── evaluator.py           # Evaluation metric benchmarks (RMSE, MAE, Precision@K)
├── templates/
│   └── index.html             # Single-page modern dark mode web UI
├── static/
│   ├── css/
│   │   └── styles.css         # Styling, glassmorphism, responsive grid & animations
│   └── js/
│       └── app.js             # Client-side API communications & dynamic renderer
└── tests/
    └── test_engine.py         # Automated unit test suite
```

---

## 🔄 System Data & Recommendation Pipeline

```mermaid
flowchart TD
    A[MovieLens Dataset / Seed Data] --> B[DataLoader Engine]
    B --> C[TF-IDF Genre Matrix]
    B --> D[User-Item Sparse Matrix]
    
    C --> E[Content-Based Engine]
    D --> F[Matrix Factorization SVD]
    
    E --> G[Hybrid Ensemble Recommender]
    F --> G
    
    H[User Rating Input from UI] --> G
    G --> I[Flask REST API /api/recommend]
    I --> J[Interactive Dark-Mode Web UI]
```

---

## 🚀 Quick Start Guide

### 1. Clone & Setup Environment
```bash
git clone https://github.com/your-username/movie-recommendation-system.git
cd movie-recommendation-system
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Download Full MovieLens Dataset (Optional)
The system automatically includes a pre-bundled seed dataset for instant startup. To download the full 100k MovieLens dataset:
```bash
python data/download_dataset.py
```

### 4. Run Server
```bash
python app.py
```
Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your web browser.

---

## 📡 REST API Reference

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `GET /` | `GET` | Renders the web interface |
| `GET /api/recommend` | `GET` | Returns personalized recommendations (`mode`, `alpha`, `genre`, `limit`) |
| `GET /api/movies` | `GET` | Search and filter movie catalog (`query`, `genre`, `limit`) |
| `POST /api/rate` | `POST` | Add/update live user rating (`movieId`, `rating`) |
| `POST /api/unrate` | `POST` | Delete user rating (`movieId`) |
| `GET /api/ratings` | `GET` | Fetch active user rating history |
| `GET /api/metrics` | `GET` | Retrieve engine accuracy evaluation metrics (RMSE, MAE, Precision@K) |

---

## 🧪 Running Automated Tests

Run the test suite to verify data loading, model calculations, and evaluation metrics:
```bash
python -m unittest discover tests
```

---

## 📄 License
Distributed under the MIT License. See `LICENSE` for details.
