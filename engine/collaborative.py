import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics.pairwise import cosine_similarity

class CollaborativeRecommender:
    def __init__(self, data_loader):
        self.loader = data_loader
        self.user_item_matrix = None
        self.svd_model = None
        self.user_factors = None
        self.item_factors = None
        self.item_sim_matrix = None
        self.build_model()

    def build_model(self):
        """Constructs User-Item Matrix and trains Matrix Factorization SVD model."""
        ratings_df = self.loader.ratings_df
        
        if ratings_df.empty:
            return

        # Pivot to User-Item Rating Matrix
        self.user_item_matrix = ratings_df.pivot(
            index='userId',
            columns='movieId',
            values='rating'
        ).fillna(0)

        # Decompose using TruncatedSVD
        n_components = min(15, min(self.user_item_matrix.shape) - 1)
        if n_components > 1:
            self.svd_model = TruncatedSVD(n_components=n_components, random_state=42)
            self.user_factors = self.svd_model.fit_transform(self.user_item_matrix)
            self.item_factors = self.svd_model.components_.T # Shape: (n_items, n_components)

        # Compute Item-Item Cosine Similarity Matrix for Collaborative Filtering
        item_matrix_filled = self.user_item_matrix.T
        self.item_sim_matrix = pd.DataFrame(
            cosine_similarity(item_matrix_filled),
            index=item_matrix_filled.index,
            columns=item_matrix_filled.index
        )

    def predict_rating(self, user_ratings, target_movie_id):
        """
        Predicts rating for target_movie_id given dynamic user_ratings dict {movieId: rating}.
        Uses item-based collaborative neighborhood weighted average.
        """
        if not user_ratings or self.item_sim_matrix is None:
            return 3.0 # Default baseline prediction

        target_m_id = int(target_movie_id)
        if target_m_id not in self.item_sim_matrix.index:
            return 3.0

        sim_scores = self.item_sim_matrix[target_m_id]
        
        weighted_sum = 0.0
        sim_sum = 0.0
        
        for m_id, rating in user_ratings.items():
            m_id = int(m_id)
            if m_id in sim_scores.index and m_id != target_m_id:
                sim = sim_scores[m_id]
                if sim > 0:
                    weighted_sum += sim * rating
                    sim_sum += sim

        if sim_sum > 0:
            pred = weighted_sum / sim_sum
            return min(5.0, max(1.0, float(pred)))
        
        return 3.0

    def recommend_for_user_ratings(self, user_ratings, top_n=10):
        """Generates collaborative recommendations for dynamic user profile."""
        movies_df = self.loader.movies_df
        rated_ids = set(int(x) for x in user_ratings.keys())

        predictions = []
        for idx, row in movies_df.iterrows():
            m_id = int(row['movieId'])
            if m_id in rated_ids:
                continue

            pred_val = self.predict_rating(user_ratings, m_id)
            
            item = row.to_dict()
            item['score'] = float(round(pred_val / 5.0, 3)) # Normalized prediction
            item['predicted_rating'] = float(round(pred_val, 1))
            item['recommendation_type'] = 'Collaborative'
            item['user_rating'] = None
            predictions.append(item)

        # Sort by predicted score
        predictions.sort(key=lambda x: x['score'], reverse=True)
        return predictions[:top_n]
