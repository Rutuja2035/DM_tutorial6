import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

class ContentBasedRecommender:
    def __init__(self, data_loader):
        self.loader = data_loader

    def get_similar_movies(self, movie_id, top_n=10):
        """Returns top_n content-similar movies for a given movie_id."""
        movies_df = self.loader.movies_df
        target_idx = movies_df.index[movies_df['movieId'] == int(movie_id)].tolist()
        
        if not target_idx:
            return []
        
        target_idx = target_idx[0]
        
        # Calculate cosine similarity between target movie and all movies
        cosine_sim = cosine_similarity(
            self.loader.tfidf_matrix[target_idx],
            self.loader.tfidf_matrix
        ).flatten()

        # Sort indices by similarity score descending
        sim_indices = cosine_sim.argsort()[::-1]
        
        results = []
        for idx in sim_indices:
            m_id = int(movies_df.iloc[idx]['movieId'])
            if m_id == int(movie_id):
                continue # Skip self
            
            item = movies_df.iloc[idx].to_dict()
            item['score'] = float(round(cosine_sim[idx], 3))
            item['user_rating'] = self.loader.user_custom_ratings.get(m_id, None)
            item['recommendation_type'] = 'Content-Based'
            results.append(item)
            
            if len(results) >= top_n:
                break

        return results

    def recommend_for_user_ratings(self, user_ratings, top_n=10):
        """
        Calculates content-based recommendation score based on user's multi-movie ratings.
        user_ratings dict: {movieId: rating_float}
        """
        if not user_ratings:
            return []

        movies_df = self.loader.movies_df
        num_movies = len(movies_df)
        weighted_scores = np.zeros(num_movies)

        for m_id, rating in user_ratings.items():
            target_idx = movies_df.index[movies_df['movieId'] == int(m_id)].tolist()
            if not target_idx:
                continue
            t_idx = target_idx[0]
            
            # Normalize rating weight around 3.0 baseline (e.g. 5 stars -> +2.0, 1 star -> -2.0)
            weight = rating - 3.0
            sims = cosine_similarity(
                self.loader.tfidf_matrix[t_idx],
                self.loader.tfidf_matrix
            ).flatten()
            
            weighted_scores += sims * weight

        # Filter out already rated movies
        rated_ids = set(user_ratings.keys())
        top_indices = weighted_scores.argsort()[::-1]

        results = []
        for idx in top_indices:
            m_id = int(movies_df.iloc[idx]['movieId'])
            if m_id in rated_ids:
                continue

            item = movies_df.iloc[idx].to_dict()
            # Normalize score for UI display [0, 1]
            raw_score = weighted_scores[idx]
            norm_score = float(round(1.0 / (1.0 + np.exp(-raw_score)), 3)) # Sigmoid mapping
            
            item['score'] = norm_score
            item['user_rating'] = None
            item['recommendation_type'] = 'Content-Based'
            results.append(item)

            if len(results) >= top_n:
                break

        return results
