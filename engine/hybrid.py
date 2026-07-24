import numpy as np
from engine.content_based import ContentBasedRecommender
from engine.collaborative import CollaborativeRecommender

class HybridRecommender:
    def __init__(self, data_loader):
        self.loader = data_loader
        self.content_engine = ContentBasedRecommender(data_loader)
        self.collab_engine = CollaborativeRecommender(data_loader)

    def recommend(self, user_ratings=None, alpha=0.5, top_n=10, genre_filter=None):
        """
        Ensemble Hybrid Recommendation Engine.
        - alpha: weight for Collaborative score (1 - alpha weight for Content-Based).
        - Handles cold-start: if no user_ratings, returns top-rated trending movies.
        """
        if user_ratings is None:
            user_ratings = self.loader.get_user_ratings()

        movies_df = self.loader.movies_df.copy()
        
        # Cold start fallback if user has provided no ratings yet
        if not user_ratings:
            return self.get_popular_recommendations(top_n=top_n, genre_filter=genre_filter)

        # Get Content-Based and Collaborative candidate lists
        content_recs = self.content_engine.recommend_for_user_ratings(user_ratings, top_n=top_n*3)
        collab_recs = self.collab_engine.recommend_for_user_ratings(user_ratings, top_n=top_n*3)

        # Map scores by movieId
        content_map = {item['movieId']: item['score'] for item in content_recs}
        collab_map = {item['movieId']: item['score'] for item in collab_recs}

        rated_ids = set(int(k) for k in user_ratings.keys())
        hybrid_results = []

        for idx, row in movies_df.iterrows():
            m_id = int(row['movieId'])
            if m_id in rated_ids:
                continue

            # Apply genre filter if specified
            if genre_filter and genre_filter != 'All':
                if genre_filter not in str(row['genres']):
                    continue

            c_score = content_map.get(m_id, 0.0)
            col_score = collab_map.get(m_id, 0.0)

            # Combined weighted score
            h_score = (alpha * col_score) + ((1.0 - alpha) * c_score)

            # Build explainability tag
            explanation = "Popular pick among film fans."
            if c_score > 0.6 and col_score > 0.6:
                explanation = "Matched both your genre taste and viewing pattern of similar users."
            elif c_score > 0.5:
                explanation = "Similar content and genres to movies in your top ratings."
            elif col_score > 0.5:
                explanation = "Users with similar rating profiles enjoyed this movie."

            item = row.to_dict()
            item['score'] = float(round(h_score, 3))
            item['content_score'] = float(round(c_score, 3))
            item['collab_score'] = float(round(col_score, 3))
            item['explanation'] = explanation
            item['recommendation_type'] = 'Hybrid Ensemble'
            item['user_rating'] = None
            hybrid_results.append(item)

        hybrid_results.sort(key=lambda x: x['score'], reverse=True)
        return hybrid_results[:top_n]

    def get_popular_recommendations(self, top_n=10, genre_filter=None):
        """Returns IMDB-style weighted average popularity fallback."""
        df = self.loader.movies_df.copy()
        
        if genre_filter and genre_filter != 'All':
            df = df[df['genres'].str.contains(genre_filter, regex=False, na=False)]

        # Weighted Rating (WR) = (v / (v+m)) * R + (m / (v+m)) * C
        C = df['vote_average'].mean() if not df.empty else 3.5
        m = df['vote_count'].quantile(0.5) if not df.empty else 1.0

        def weighted_rating(x):
            v = x['vote_count']
            R = x['vote_average']
            return (v / (v + m) * R) + (m / (v + m) * C)

        df['weighted_score'] = df.apply(weighted_rating, axis=1)
        df = df.sort_values('weighted_score', ascending=False)

        results = []
        for _, row in df.head(top_n).iterrows():
            item = row.to_dict()
            item['score'] = float(round(row['weighted_score'] / 5.0, 3))
            item['explanation'] = "Top rated community choice (High rating & vote volume)."
            item['recommendation_type'] = 'Top Trending'
            item['user_rating'] = self.loader.user_custom_ratings.get(int(row['movieId']), None)
            results.append(item)

        return results
