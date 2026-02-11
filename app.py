"""
Flask web application for Movie Publisher
Serves on 192.168.0.101:5000
"""
from flask import Flask, render_template, jsonify, request
from tmdb import get_daily_movies, search_movies, filter_movies, get_genres
from telegram_bot import publish_movie
from archive import load_archive, archive_movie, remove_archived_movie, clear_archive
import requests
import logging

# تهيئة التسجيل
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['JSON_ARABIC_SUPPORT'] = True

# Cache movies to avoid repeated API calls
cached_movies = None

def get_movies():
    global cached_movies
    if cached_movies is None:
        cached_movies = [m for m in get_daily_movies() if m.get("poster_path")]
    return cached_movies

@app.route('/')
def index():
    """Main page with movie grid"""
    movies = get_movies()
    return render_template('index.html', movies=movies)

@app.route('/test')
def test():
    """Test API endpoint"""
    return render_template('test.html')

@app.route('/api/movies')
def api_movies():
    """API endpoint to get all movies"""
    movies = get_movies()
    return jsonify(movies)

@app.route('/api/search')
def api_search():
    """API endpoint to search movies"""
    query = request.args.get('query', request.args.get('q', '')).strip()
    if not query or len(query) < 2:
        return jsonify([])
    
    results = search_movies(query)
    return jsonify(results)

@app.route('/api/filter')
def api_filter():
    """API endpoint to filter movies"""
    year = request.args.get('year', '')
    language = request.args.get('language', '')
    genres = request.args.getlist('genres')
    
    logger.info(f'فلترة الأفلام: السنة={year}, اللغة={language}, الأنواع={genres}')
    
    results = filter_movies(year=year if year else None, 
                          language=language if language else None, 
                          genres=genres if genres else None)
    return jsonify(results)

@app.route('/api/genres')
def api_genres():
    """API endpoint to get genres"""
    genres = get_genres()
    logger.info(f'تم جلب {len(genres)} نوع')
    return jsonify(genres)

@app.route('/api/movie-details/<int:movie_id>')
def api_movie_details_search(movie_id):
    """API endpoint to get movie details by ID from TMDB"""
    from tmdb import API_KEY
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}"
        params = {
            "api_key": API_KEY,
            "language": "ar"
        }
        response = requests.get(url, params=params).json()
        return jsonify(response)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/archive')
def api_archive():
    """API endpoint to get archived published movies"""
    return jsonify(load_archive())


@app.route('/api/archive/<int:movie_id>', methods=['DELETE'])
def api_archive_delete(movie_id):
    """API endpoint to delete one archived movie"""
    deleted = remove_archived_movie(movie_id)
    if deleted:
        return jsonify({"success": True, "message": "تم حذف الفيلم من الأرشيف"})
    return jsonify({"success": False, "error": "الفيلم غير موجود في الأرشيف"}), 404


@app.route('/api/archive/clear', methods=['POST'])
def api_archive_clear():
    """API endpoint to clear archive"""
    clear_archive()
    return jsonify({"success": True, "message": "تم تفريغ الأرشيف"})


@app.route('/api/movie/<int:movie_id>')
def api_movie_details(movie_id):
    """API endpoint to get movie details"""
    movies = get_movies()
    movie = next((m for m in movies if m.get("id") == movie_id), None)
    if movie:
        return jsonify(movie)
    return jsonify({"error": "Movie not found"}), 404

@app.route('/api/publish', methods=['POST'])
def api_publish():
    """API endpoint to publish a movie to Telegram"""
    try:
        # التحقق من أن البيانات موجودة
        if not request.is_json:
            logger.error('الطلب لا يحتوي على JSON')
            return jsonify({"success": False, "error": "الطلب يجب أن يحتوي على JSON"}), 400
        
        data = request.get_json()
        logger.info(f'البيانات المستقبلة: {data}')
        
        if not data:
            logger.error('البيانات فارغة')
            return jsonify({"success": False, "error": "لم يتم استقبال بيانات"}), 400
        
        movie_id = data.get('movie_id')
        
        if not movie_id:
            logger.error('معرف الفيلم مفقود')
            return jsonify({"success": False, "error": "معرف الفيلم مفقود"}), 400
        
        # تحويل إلى عدد صحيح
        try:
            movie_id = int(movie_id)
        except (ValueError, TypeError):
            logger.error(f'معرف الفيلم غير صحيح: {movie_id}')
            return jsonify({"success": False, "error": f"معرف الفيلم غير صحيح: {movie_id}"}), 400
        
        logger.info(f'محاولة نشر الفيلم: {movie_id}')
        
        # محاولة البحث عن الفيلم في القائمة المحفوظة أولاً
        movies = get_movies()
        movie = next((m for m in movies if m.get("id") == movie_id), None)
        
        # إذا لم نجده، جلب تفاصيله من TMDB
        if not movie:
            try:
                from tmdb import API_KEY
                url = f"https://api.themoviedb.org/3/movie/{movie_id}"
                params = {
                    "api_key": API_KEY,
                    "language": "ar"
                }
                logger.info(f'جاري جلب تفاصيل الفيلم من TMDB: {movie_id}')
                response = requests.get(url, params=params, timeout=10).json()
                
                if response.get("id"):
                    movie = response
                    logger.info(f'تم جلب الفيلم بنجاح: {movie.get("title")}')
                else:
                    logger.error(f'الرد من TMDB لا يحتوي على معرف: {response}')
                    return jsonify({"success": False, "error": "الفيلم غير موجود في TMDB"}), 404
            except Exception as e:
                logger.error(f'خطأ في جلب بيانات الفيلم: {str(e)}')
                return jsonify({"success": False, "error": f"فشل جلب بيانات الفيلم: {str(e)}"}), 500
        
        if not movie:
            logger.error(f'لم يتم العثور على الفيلم: {movie_id}')
            return jsonify({"success": False, "error": f"لم يتم العثور على الفيلم {movie_id}"}), 404
        
        try:
            movie_title = movie.get("title", "بدون عنوان")
            logger.info(f'جاري نشر الفيلم: {movie_title}')
            publish_movie(movie)
            archived_entry = archive_movie(movie)
            logger.info(f"✅ تمت أرشفة الفيلم: {archived_entry.get('movie_id')}")
            logger.info(f'✅ تم نشر الفيلم بنجاح: {movie_title}')
            return jsonify({"success": True, "message": f"تم نشر الفيلم '{movie_title}' بنجاح", "archived": archived_entry})
        except Exception as e:
            logger.error(f'خطأ في النشر: {str(e)}', exc_info=True)
            return jsonify({"success": False, "error": f"خطأ في النشر: {str(e)}"}), 500
    
    except Exception as e:
        logger.error(f'خطأ عام في /api/publish: {str(e)}', exc_info=True)
        return jsonify({"success": False, "error": f"خطأ عام: {str(e)}"}), 500

@app.route('/refresh')
def refresh():
    """Refresh the movie cache"""
    global cached_movies
    cached_movies = None
    return jsonify({"success": True, "message": "تم تحديث قائمة الأفلام"})

if __name__ == '__main__':
    # Listen on all interfaces (0.0.0.0) to allow access from other machines
    app.run(host='0.0.0.0', port=5000, debug=True)
