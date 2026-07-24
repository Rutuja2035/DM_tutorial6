import os
from flask import Flask, render_template, request, jsonify
from engine.data_loader import DataLoader
from engine.content_based import ContentBasedRecommender
from engine.collaborative import CollaborativeRecommender
from engine.hybrid import HybridRecommender
from engine.evaluator import ModelEvaluator

app = Flask(__name__, template_folder="templates", static_folder="static")

# Initialize Data Loader & Recommendation Engines
print("[*] Initializing Movie Recommendation Engine...")
data_loader = DataLoader(force_seed=False)
content_engine = ContentBasedRecommender(data_loader)
collab_engine = CollaborativeRecommender(data_loader)
hybrid_engine = HybridRecommender(data_loader)
evaluator = ModelEvaluator(data_loader)
print("[+] Engine startup complete!")

@app.route('/')
def index():
    """Renders main Web Application interface."""
    return render_template('index.html')

@app.route('/api/movies', methods=['GET'])
def get_movies():
    """API endpoint to search and filter movies."""
    query = request.args.get('query', default='', type=str)
    genre = request.args.get('genre', default=None, type=str)
    min_rating = request.args.get('min_rating', default=0.0, type=float)
    limit = request.args.get('limit', default=30, type=int)

    movies = data_loader.search_movies(
        query=query,
        genre=genre,
        min_rating=min_rating,
        limit=limit
    )
    return jsonify({'status': 'success', 'count': len(movies), 'data': movies})

@app.route('/api/movie/<int:movie_id>', methods=['GET'])
def get_movie_detail(movie_id):
    """API endpoint for single movie details and content-similar recommendations."""
    movie = data_loader.get_movie_by_id(movie_id)
    if not movie:
        return jsonify({'status': 'error', 'message': 'Movie not found'}), 404

    similar = content_engine.get_similar_movies(movie_id, top_n=6)
    return jsonify({
        'status': 'success',
        'movie': movie,
        'similar_movies': similar
    })

@app.route('/api/rate', methods=['POST'])
def rate_movie():
    """API endpoint to dynamically rate a movie."""
    data = request.get_json() or {}
    movie_id = data.get('movieId')
    rating = data.get('rating')

    if not movie_id or rating is None:
        return jsonify({'status': 'error', 'message': 'movieId and rating are required'}), 400

    try:
        movie_id = int(movie_id)
        rating = float(rating)
        if not (0.5 <= rating <= 5.0):
            return jsonify({'status': 'error', 'message': 'Rating must be between 0.5 and 5.0'}), 400

        data_loader.add_user_rating(movie_id, rating)
        user_ratings = data_loader.get_user_ratings()
        
        return jsonify({
            'status': 'success',
            'message': f'Rating {rating} stars added for Movie ID {movie_id}',
            'rated_count': len(user_ratings),
            'ratings': user_ratings
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/unrate', methods=['POST'])
def unrate_movie():
    """API endpoint to remove a user rating."""
    data = request.get_json() or {}
    movie_id = data.get('movieId')
    if not movie_id:
        return jsonify({'status': 'error', 'message': 'movieId required'}), 400

    data_loader.remove_user_rating(int(movie_id))
    user_ratings = data_loader.get_user_ratings()
    return jsonify({
        'status': 'success',
        'message': f'Removed rating for Movie ID {movie_id}',
        'rated_count': len(user_ratings),
        'ratings': user_ratings
    })

@app.route('/api/ratings', methods=['GET'])
def get_user_ratings():
    """Returns active user rated movies with metadata."""
    ratings_dict = data_loader.get_user_ratings()
    rated_movies = []
    
    for m_id, r_val in ratings_dict.items():
        m_info = data_loader.get_movie_by_id(m_id)
        if m_info:
            m_info['user_rating'] = r_val
            rated_movies.append(m_info)

    return jsonify({
        'status': 'success',
        'count': len(rated_movies),
        'data': rated_movies
    })

@app.route('/api/recommend', methods=['GET'])
def get_recommendations():
    """
    Primary Recommendation API endpoint.
    Params:
      - mode: 'hybrid', 'content', 'collaborative', 'popular'
      - alpha: weight float between 0.0 and 1.0
      - genre: genre filter string
      - limit: number of recommendations (default 12)
    """
    mode = request.args.get('mode', default='hybrid', type=str)
    alpha = request.args.get('alpha', default=0.5, type=float)
    genre = request.args.get('genre', default=None, type=str)
    limit = request.args.get('limit', default=12, type=int)

    user_ratings = data_loader.get_user_ratings()

    if mode == 'content':
        if not user_ratings:
            recs = hybrid_engine.get_popular_recommendations(top_n=limit, genre_filter=genre)
        else:
            recs = content_engine.recommend_for_user_ratings(user_ratings, top_n=limit)
    elif mode == 'collaborative':
        if not user_ratings:
            recs = hybrid_engine.get_popular_recommendations(top_n=limit, genre_filter=genre)
        else:
            recs = collab_engine.recommend_for_user_ratings(user_ratings, top_n=limit)
    elif mode == 'popular':
        recs = hybrid_engine.get_popular_recommendations(top_n=limit, genre_filter=genre)
    else: # 'hybrid'
        recs = hybrid_engine.recommend(
            user_ratings=user_ratings,
            alpha=alpha,
            top_n=limit,
            genre_filter=genre
        )

    return jsonify({
        'status': 'success',
        'mode': mode,
        'user_ratings_count': len(user_ratings),
        'count': len(recs),
        'recommendations': recs
    })

@app.route('/api/genres', methods=['GET'])
def get_genres():
    """Returns unique genre list."""
    return jsonify({
        'status': 'success',
        'genres': ['All'] + data_loader.genres_list
    })

@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    """Returns engine evaluation metrics."""
    metrics = evaluator.evaluate_collaborative()
    return jsonify({
        'status': 'success',
        'metrics': metrics
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"[*] Launching Movie Recommendation Server on http://127.0.0.1:{port}")
    app.run(host='0.0.0.0', port=port, debug=True)
