#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
اختبار سريع لـ API endpoints
"""
import requests
import json

BASE_URL = "http://localhost:5000"

print("=" * 50)
print("اختبار Movie Publisher API")
print("=" * 50)

# اختبار 1: جلب الأفلام
print("\n1️⃣ اختبار /api/movies")
try:
    response = requests.get(f"{BASE_URL}/api/movies")
    print(f"   الحالة: {response.status_code}")
    if response.status_code == 200:
        movies = response.json()
        print(f"   ✅ تم جلب {len(movies)} فيلم")
        if movies:
            print(f"   أول فيلم: {movies[0].get('title')}")
    else:
        print(f"   ❌ خطأ: {response.text}")
except Exception as e:
    print(f"   ❌ خطأ في الاتصال: {e}")

# اختبار 2: البحث
print("\n2️⃣ اختبار /api/search")
try:
    response = requests.get(f"{BASE_URL}/api/search?q=avatar")
    print(f"   الحالة: {response.status_code}")
    if response.status_code == 200:
        results = response.json()
        print(f"   ✅ تم جلب {len(results)} نتيجة")
        if results:
            print(f"   أول نتيجة: {results[0].get('title')} (ID: {results[0].get('id')})")
    else:
        print(f"   ❌ خطأ: {response.text}")
except Exception as e:
    print(f"   ❌ خطأ في الاتصال: {e}")

# اختبار 3: جلب تفاصيل فيلم
print("\n3️⃣ اختبار /api/movie-details/<id>")
try:
    response = requests.get(f"{BASE_URL}/api/movie-details/680")  # Pulp Fiction
    print(f"   الحالة: {response.status_code}")
    if response.status_code == 200:
        movie = response.json()
        if "error" not in movie:
            print(f"   ✅ تم جلب الفيلم: {movie.get('title')}")
            print(f"   التقييم: {movie.get('vote_average')}/10")
        else:
            print(f"   ❌ خطأ: {movie.get('error')}")
    else:
        print(f"   ❌ خطأ: {response.text}")
except Exception as e:
    print(f"   ❌ خطأ في الاتصال: {e}")

# اختبار 4: النشر (بدون فيلم حقيقي)
print("\n4️⃣ اختبار /api/publish")
try:
    response = requests.post(
        f"{BASE_URL}/api/publish",
        json={"movie_id": 680},
        headers={"Content-Type": "application/json"}
    )
    print(f"   الحالة: {response.status_code}")
    data = response.json()
    if response.status_code == 200:
        if data.get("success"):
            print(f"   ✅ {data.get('message')}")
        else:
            print(f"   ⚠️ {data.get('error')}")
    else:
        print(f"   ❌ الحالة: {response.status_code}")
        print(f"   الرد: {data}")
except Exception as e:
    print(f"   ❌ خطأ في الاتصال: {e}")

# اختبار 5: التحديث
print("\n5️⃣ اختبار /refresh")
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

print("\n" + "=" * 50)
print("انتهى الاختبار")
print("=" * 50)
