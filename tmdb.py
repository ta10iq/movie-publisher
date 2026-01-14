import requests
import random

API_KEY = "84fb2a181b30c2e0317833f50e355d3b"
LANG = "ar"
NETFLIX_ID = 8  # TMDb Provider ID for Netflix

def get_daily_movies():
    page = random.randint(1, 10)
    url = "https://api.themoviedb.org/3/discover/movie"
    params = {
        "api_key": API_KEY,
        "language": LANG,
        "sort_by": "popularity.desc",
        "page": page,
        "with_watch_providers": NETFLIX_ID,
        "watch_region": "US"
    }
    r = requests.get(url, params=params).json()
    return r["results"][:20]

def search_movies(query):
    """البحث عن الأفلام حسب الكلمة المفتاحية"""
    if not query or len(query.strip()) < 2:
        return []
    
    url = "https://api.themoviedb.org/3/search/movie"
    params = {
        "api_key": API_KEY,
        "query": query,
        "language": LANG,
        "page": 1
    }
    try:
        r = requests.get(url, params=params, timeout=5).json()
        movies = r.get("results", [])
        return [m for m in movies if m.get("poster_path") and m.get("vote_average", 0) > 0][:15]
    except:
        return []

def filter_movies(year=None, language=None, genres=None):
    """فلترة الأفلام حسب السنة واللغة والنوع"""
    url = "https://api.themoviedb.org/3/discover/movie"
    params = {
        "api_key": API_KEY,
        "language": LANG,
        "sort_by": "popularity.desc",
        "page": 1,
    }
    
    # إضافة السنة
    if year:
        try:
            year = int(year)
            params["primary_release_year"] = year
        except ValueError:
            pass
    
    # إضافة اللغة
    if language:
        params["with_original_language"] = language
    
    # إضافة الأنواع
    if genres:
        if isinstance(genres, list):
            params["with_genres"] = ",".join(str(g) for g in genres)
        else:
            params["with_genres"] = str(genres)
    
    try:
        r = requests.get(url, params=params, timeout=10).json()
        movies = r.get("results", [])
        return [m for m in movies if m.get("poster_path")][:20]
    except Exception as e:
        print(f"خطأ في الفلترة: {e}")
        return []

def get_genres():
    """الحصول على قائمة الأنواع"""
    url = "https://api.themoviedb.org/3/genre/movie/list"
    params = {
        "api_key": API_KEY,
        "language": LANG
    }
    try:
        r = requests.get(url, params=params, timeout=5).json()
        return r.get("genres", [])
    except:
        return []

# اختبار
if __name__ == "__main__":
    movies = get_daily_movies()
    for m in movies:
        print(m["title"])
