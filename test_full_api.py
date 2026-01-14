#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
اختبار سريع لـ API endpoints
قم بتشغيل هذا الملف بعد تشغيل خادم Flask
"""
import requests
import json

BASE_URL = "http://localhost:5000"

print("\n" + "=" * 60)
print("🧪 اختبار Movie Publisher API")
print("=" * 60)

# اختبار 1: البحث
print("\n1️⃣ اختبار البحث (/api/search)")
print("-" * 60)
try:
    query = "avatar"
    response = requests.get(f"{BASE_URL}/api/search?q={query}")
    print(f"   الحالة: {response.status_code}")
    
    if response.status_code == 200:
        results = response.json()
        print(f"   ✅ تم جلب {len(results)} نتيجة للبحث عن '{query}'")
        
        if results:
            movie = results[0]
            movie_id = movie['id']
            movie_title = movie['title']
            print(f"   أول فيلم: {movie_title} (ID: {movie_id})")
    else:
        print(f"   ❌ خطأ: {response.text}")
except Exception as e:
    print(f"   ❌ خطأ في الاتصال: {e}")

# اختبار 2: جلب تفاصيل الفيلم
print("\n2️⃣ اختبار جلب التفاصيل (/api/movie-details/<id>)")
print("-" * 60)
try:
    test_movie_id = 550  # Fight Club
    response = requests.get(f"{BASE_URL}/api/movie-details/{test_movie_id}")
    print(f"   الحالة: {response.status_code}")
    
    if response.status_code == 200:
        movie = response.json()
        if "error" not in movie:
            print(f"   ✅ تم جلب الفيلم: {movie.get('title')}")
            print(f"   التقييم: {movie.get('vote_average')}/10")
            print(f"   له poster_path؟ {'نعم ✅' if movie.get('poster_path') else 'لا ❌'}")
            print(f"   له overview؟ {'نعم ✅' if movie.get('overview') else 'لا ❌'}")
        else:
            print(f"   ❌ خطأ: {movie.get('error')}")
    else:
        print(f"   ❌ خطأ: {response.text}")
except Exception as e:
    print(f"   ❌ خطأ في الاتصال: {e}")

# اختبار 3: النشر
print("\n3️⃣ اختبار النشر (/api/publish)")
print("-" * 60)
try:
    # استخدام نفس الفيلم من الاختبار السابق
    test_movie_id = 550  # Fight Club
    
    payload = {"movie_id": test_movie_id}
    print(f"   إرسال البيانات: {json.dumps(payload)}")
    
    response = requests.post(
        f"{BASE_URL}/api/publish",
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=30
    )
    
    print(f"   الحالة: {response.status_code}")
    data = response.json()
    
    if response.status_code == 200:
        if data.get("success"):
            print(f"   ✅ {data.get('message')}")
        else:
            print(f"   ⚠️ فشل: {data.get('error')}")
    else:
        print(f"   ❌ الحالة: {response.status_code}")
        print(f"   الرد: {data}")
except requests.exceptions.Timeout:
    print(f"   ⏱️ انتهت المهلة الزمنية - قد يكون البوت مشغول")
except Exception as e:
    print(f"   ❌ خطأ في الاتصال: {e}")

# اختبار 4: قائمة الأفلام
print("\n4️⃣ اختبار قائمة الأفلام (/api/movies)")
print("-" * 60)
try:
    response = requests.get(f"{BASE_URL}/api/movies")
    print(f"   الحالة: {response.status_code}")
    
    if response.status_code == 200:
        movies = response.json()
        print(f"   ✅ تم جلب {len(movies)} فيلم من القائمة")
        
        if movies:
            movie = movies[0]
            print(f"   أول فيلم: {movie.get('title')} (⭐ {movie.get('vote_average')}/10)")
except Exception as e:
    print(f"   ❌ خطأ في الاتصال: {e}")

# اختبار 5: التحديث
print("\n5️⃣ اختبار التحديث (/refresh)")
print("-" * 60)
try:
    response = requests.get(f"{BASE_URL}/refresh")
    print(f"   الحالة: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ {data.get('message')}")
    else:
        print(f"   ❌ خطأ: {response.text}")
except Exception as e:
    print(f"   ❌ خطأ في الاتصال: {e}")

print("\n" + "=" * 60)
print("✅ انتهى الاختبار")
print("=" * 60 + "\n")
