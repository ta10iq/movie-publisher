# telegram_bot.py
import logging
import requests

# تهيئة التسجيل
logger = logging.getLogger(__name__)

TOKEN = "8386324730:AAEeztB-QX1uZzBNQ5HLwLZgHG7waHG8yss"
CHANNEL = "@artflix10"

def send_movie_to_telegram(movie):
    """نشر الفيلم على Telegram باستخدام Bot API"""
    poster_path = movie.get("poster_path")
    if not poster_path:
        logger.warning(f"الفيلم '{movie.get('title')}' بدون صورة")
        return False
    
    poster = "https://image.tmdb.org/t/p/w500" + poster_path
    title = movie.get("title", "بدون عنوان")
    vote_average = movie.get("vote_average", 0)
    overview = movie.get("overview", "لا يوجد وصف متاح")
    
    caption = f"""🎬 *{title}*
⭐ {vote_average}/10

📝 {overview}

🍿 مشاهدة ممتعة"""
    
    try:
        # استخدام Telegram Bot API مباشرة
        url = f"https://api.telegram.org/bot{TOKEN}/sendPhoto"
        
        logger.info(f'جاري إرسال الفيلم: {title}')
        
        files = {
            'photo': ('image.jpg', requests.get(poster, timeout=10).content)
        }
        
        data = {
            'chat_id': CHANNEL,
            'caption': caption,
            'parse_mode': 'Markdown'
        }
        
        response = requests.post(url, files=files, data=data, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get('ok'):
            logger.info(f'✅ تم نشر الفيلم بنجاح: {title}')
            return True
        else:
            error_msg = result.get('description', 'خطأ غير معروف')
            logger.error(f'❌ فشل النشر: {error_msg}')
            raise Exception(error_msg)
            
    except requests.exceptions.Timeout:
        logger.error(f'❌ انتهت المهلة الزمنية عند تحميل الصورة أو الاتصال')
        raise Exception("انتهت المهلة الزمنية")
    except requests.exceptions.RequestException as e:
        logger.error(f'❌ خطأ في الاتصال: {str(e)}')
        raise Exception(f"خطأ في الاتصال: {str(e)}")
    except Exception as e:
        logger.error(f'❌ خطأ عام: {str(e)}')
        raise

def publish_movie(movie):
    """نشر الفيلم على القناة"""
    try:
        logger.info(f'جاري نشر الفيلم: {movie.get("title")}')
        success = send_movie_to_telegram(movie)
        if success:
            logger.info(f'✅ تم نشر الفيلم بنجاح: {movie.get("title")}')
        else:
            logger.error(f'❌ فشل نشر الفيلم: {movie.get("title")}')
            raise Exception("فشل النشر")
    except Exception as e:
        logger.error(f'❌ خطأ في النشر: {str(e)}', exc_info=True)
        raise
        raise
