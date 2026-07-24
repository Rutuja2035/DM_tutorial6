import unittest
from engine.data_loader import DataLoader
from engine.content_based import ContentBasedRecommender
from engine.collaborative import CollaborativeRecommender
from engine.hybrid import HybridRecommender
from engine.evaluator import ModelEvaluator

class TestRecommendationEngine(unittest.TestCase):
    def setUp(self):
        """Initializes test environment with seed dataset."""
        self.loader = DataLoader(force_seed=True)
        self.content_engine = ContentBasedRecommender(self.loader)
        self.collab_engine = CollaborativeRecommender(self.loader)
        self.hybrid_engine = HybridRecommender(self.loader)

    def test_data_loader(self):
        """Tests that movies and ratings load properly."""
        self.assertGreater(len(self.loader.movies_df), 0)
        self.assertGreater(len(self.loader.ratings_df), 0)
        self.assertIsNotNone(self.loader.tfidf_matrix)

    def test_content_based_recommendation(self):
        """Tests content-based movie similarity."""
        sims = self.content_engine.get_similar_movies(movie_id=1, top_n=5)
        self.assertIsInstance(sims, list)
        self.assertLessEqual(len(sims), 5)
        if sims:
            self.assertIn('score', sims[0])

    def test_user_rating_flow(self):
        """Tests dynamic user rating updates and live hybrid recommendations."""
        self.loader.add_user_rating(21, 5.0) # Matrix (Sci-Fi)
        self.loader.add_user_rating(22, 5.0) # Inception (Sci-Fi)
        
        recs = self.hybrid_engine.recommend(alpha=0.5, top_n=5)
        self.assertIsInstance(recs, list)
        self.assertGreater(len(recs), 0)

    def test_evaluator_metrics(self):
        """Tests model evaluation output structure."""
        evaluator = ModelEvaluator(self.loader)
        metrics = evaluator.evaluate_collaborative()
        self.assertIn('rmse', metrics)
        self.assertIn('precision_at_k', metrics)

if __name__ == '__main__':
    unittest.main()
