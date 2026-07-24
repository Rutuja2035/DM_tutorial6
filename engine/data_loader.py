import os
import re
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from data.download_dataset import get_dataset_paths

class DataLoader:
    def __init__(self, force_seed=False):
        self.force_seed = force_seed
        self.movies_df = None
        self.ratings_df = None
        self.tfidf_matrix = None
        self.tfidf_vectorizer = None
        self.genres_list = []
        self.user_custom_ratings = {} # {movieId: rating_float}
        self.load_data()

    def load_data(self):
        """Loads dataset, cleans titles/genres, extracts features."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if self.force_seed:
            movies_path = os.path.join(base_dir, "data", "movies_seed.csv")
            ratings_path = os.path.join(base_dir, "data", "ratings_seed.csv")
        else:
            movies_path, ratings_path = get_dataset_paths()

        print(f"[*] Loading data from: {movies_path}")
        self.movies_df = pd.read_csv(movies_path)
        self.ratings_df = pd.read_csv(ratings_path)

        # Preprocessing Movies
        self.movies_df['movieId'] = self.movies_df['movieId'].astype(int)
        
        # Format poster URL fallback if missing
        if 'poster' not in self.movies_df.columns:
            self.movies_df['poster'] = 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=400&q=80'

        # Extract Year if not present
        if 'year' not in self.movies_df.columns:
            def extract_year(title):
                match = re.search(r'\((\d{4})\)', str(title))
                return int(match.group(1)) if match else 2000
            self.movies_df['year'] = self.movies_df['title'].apply(extract_year)

        # Clean Genres feature string for TF-IDF
        def format_genres(g_str):
            if pd.isna(g_str) or g_str == '(no genres listed)':
                return ''
            return str(g_str).replace('|', ' ')

        self.movies_df['genres_formatted'] = self.movies_df['genres'].apply(format_genres)
        
        # Build master list of unique genres
        all_genres = set()
        for g_str in self.movies_df['genres'].dropna():
            for g in str(g_str).split('|'):
                if g and g != '(no genres listed)':
                    all_genres.add(g)
        self.genres_list = sorted(list(all_genres))

        # Calculate basic movie statistics
        rating_stats = self.ratings_df.groupby('movieId').agg(
            vote_count=('rating', 'count'),
            vote_average=('rating', 'mean')
        ).reset_index()

        self.movies_df = pd.merge(self.movies_df, rating_stats, on='movieId', how='left')
        self.movies_df['vote_count'] = self.movies_df['vote_count'].fillna(0).astype(int)
        self.movies_df['vote_average'] = self.movies_df['vote_average'].fillna(0.0).round(1)

        # Pre-compute TF-IDF matrix for content-based similarity
        self.tfidf_vectorizer = TfidfVectorizer(stop_words='english')
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(self.movies_df['genres_formatted'])
        
        print(f"[+] Loaded {len(self.movies_df)} movies and {len(self.ratings_df)} rating entries.")

    def get_movie_by_id(self, movie_id):
        """Returns single movie record dict."""
        m = self.movies_df[self.movies_df['movieId'] == int(movie_id)]
        if not m.empty:
            rec = m.iloc[0].to_dict()
            if int(movie_id) in self.user_custom_ratings:
                rec['user_rating'] = self.user_custom_ratings[int(movie_id)]
            return rec
        return None

    def search_movies(self, query='', genre=None, min_rating=0.0, limit=20):
        """Filters and searches movies for UI display and autocompletion."""
        df = self.movies_df.copy()
        
        if query:
            q_lower = query.lower()
            df = df[df['title'].str.lower().str.contains(q_lower, na=False)]
            
        if genre and genre != 'All':
            df = df[df['genres'].str.contains(genre, regex=False, na=False)]

        if min_rating > 0:
            df = df[df['vote_average'] >= min_rating]

        # Attach custom user ratings if available
        records = df.head(limit).to_dict(orient='records')
        for r in records:
            r_id = int(r['movieId'])
            r['user_rating'] = self.user_custom_ratings.get(r_id, None)

        return records

    def add_user_rating(self, movie_id, rating):
        """Records dynamic live user rating."""
        self.user_custom_ratings[int(movie_id)] = float(rating)

    def remove_user_rating(self, movie_id):
        """Removes custom user rating."""
        self.user_custom_ratings.pop(int(movie_id), None)

    def get_user_ratings(self):
        """Returns user custom ratings dict."""
        return self.user_custom_ratings
