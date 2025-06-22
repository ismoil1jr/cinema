# Enhanced sample data creation script for KinoBox.uz
import os
import django
from datetime import datetime, timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kinobox.settings')
django.setup()

from movies.models import *
from django.contrib.auth.models import User

# Create subscription plans
plans_data = [
    {
        'name': 'start',
        'price': 0,
        'device_limit': 1,
        'description': 'Bepul rejа - faqat promokod bilan',
        'features': ['Faqat promokod bilan kino', 'SD sifat', '1 qurilma', 'Reklama bor']
    },
    {
        'name': 'lite',
        'price': 15000,
        'device_limit': 1,
        'description': 'Boshlang\'ich reja - 1 qurilma',
        'features': ['Lite filmlar', 'HD sifat', '1 qurilma', 'Reklama yo\'q']
    },
    {
        'name': 'pro',
        'price': 25000,
        'device_limit': 3,
        'description': 'Professional reja - 3 qurilma',
        'features': ['Lite + Pro filmlar', 'Full HD sifat', '3 qurilma', 'Yuklab olish']
    },
    {
        'name': 'premium',
        'price': 35000,
        'device_limit': 10,
        'description': 'Premium reja - cheksiz imkoniyatlar',
        'features': ['Barcha filmlar', '4K Ultra HD', '10 qurilma', 'Yangi filmlar birinchi']
    }
]

print("Creating subscription plans...")
for plan_data in plans_data:
    plan, created = SubscriptionPlan.objects.get_or_create(
        name=plan_data['name'],
        defaults=plan_data
    )
    if created:
        print(f"Created plan: {plan_data['name']}")

# Create promo codes
promo_codes = [
    {
        'code': 'KINOBOXCHILAR',
        'discount_percent': 100,
        'usage_limit': 1000,
        'is_active': True
    },
    {
        'code': 'YANGIOY2024',
        'discount_percent': 50,
        'usage_limit': 500,
        'is_active': True
    },
    {
        'code': 'BEPUL30KUN',
        'discount_percent': 100,
        'usage_limit': 100,
        'is_active': True
    }
]

print("Creating promo codes...")
for promo_data in promo_codes:
    promo, created = PromoCode.objects.get_or_create(
        code=promo_data['code'],
        defaults=promo_data
    )
    if created:
        print(f"Created promo code: {promo_data['code']}")

# Create countries
countries_data = [
    {'name': 'O\'zbekiston', 'code': 'UZ'},
    {'name': 'AQSh', 'code': 'US'},
    {'name': 'Buyuk Britaniya', 'code': 'GB'},
    {'name': 'Fransiya', 'code': 'FR'},
    {'name': 'Germaniya', 'code': 'DE'},
    {'name': 'Rossiya', 'code': 'RU'},
    {'name': 'Hindiston', 'code': 'IN'},
    {'name': 'Yaponiya', 'code': 'JP'},
    {'name': 'Janubiy Koreya', 'code': 'KR'},
]

print("Creating countries...")
for country_data in countries_data:
    country, created = Country.objects.get_or_create(
        code=country_data['code'],
        defaults=country_data
    )
    if created:
        print(f"Created country: {country_data['name']}")

# Create directors
directors_data = [
    {
        'name': 'Christopher Nolan',
        'biography': 'Ingliz rejissyor, Inception va Dark Knight filmlarining yaratuvchisi.',
        'country': Country.objects.get(code='GB')
    },
    {
        'name': 'Quentin Tarantino',
        'biography': 'Amerikalik rejissyor, Pulp Fiction va Kill Bill filmlarining yaratuvchisi.',
        'country': Country.objects.get(code='US')
    },
    {
        'name': 'Martin Scorsese',
        'biography': 'Amerikalik rejissyor, Goodfellas va The Wolf of Wall Street filmlarining yaratuvchisi.',
        'country': Country.objects.get(code='US')
    }
]

print("Creating directors...")
for director_data in directors_data:
    director, created = Director.objects.get_or_create(
        name=director_data['name'],
        defaults=director_data
    )
    if created:
        print(f"Created director: {director_data['name']}")

# Create actors
actors_data = [
    {
        'name': 'Leonardo DiCaprio',
        'biography': 'Amerikalik aktyor, Titanic va Inception filmlarida rol o\'ynagan.',
        'country': Country.objects.get(code='US')
    },
    {
        'name': 'Robert Downey Jr.',
        'biography': 'Amerikalik aktyor, Iron Man rolini ijro etgan.',
        'country': Country.objects.get(code='US')
    },
    {
        'name': 'Scarlett Johansson',
        'biography': 'Amerikalik aktrisa, Black Widow rolini ijro etgan.',
        'country': Country.objects.get(code='US')
    },
    {
        'name': 'Tom Hanks',
        'biography': 'Amerikalik aktyor, Forrest Gump filmidagi roli bilan mashhur.',
        'country': Country.objects.get(code='US')
    }
]

print("Creating actors...")
for actor_data in actors_data:
    actor, created = Actor.objects.get_or_create(
        name=actor_data['name'],
        defaults=actor_data
    )
    if created:
        print(f"Created actor: {actor_data['name']}")

# Update movies with enhanced data
lite_plan = SubscriptionPlan.objects.get(name='lite')
pro_plan = SubscriptionPlan.objects.get(name='pro')
premium_plan = SubscriptionPlan.objects.get(name='premium')

movies_update = [
    {
        'title': 'Avengers: Endgame',
        'required_plan': premium_plan,
        'director': Director.objects.get(name='Christopher Nolan'),
        'country': Country.objects.get(code='US'),
        'actors': ['Robert Downey Jr.', 'Scarlett Johansson']
    },
    {
        'title': 'The Dark Knight',
        'required_plan': pro_plan,
        'director': Director.objects.get(name='Christopher Nolan'),
        'country': Country.objects.get(code='US'),
        'actors': ['Leonardo DiCaprio']
    },
    {
        'title': 'Inception',
        'required_plan': pro_plan,
        'director': Director.objects.get(name='Christopher Nolan'),
        'country': Country.objects.get(code='US'),
        'actors': ['Leonardo DiCaprio']
    },
    {
        'title': 'Pulp Fiction',
        'required_plan': lite_plan,
        'director': Director.objects.get(name='Quentin Tarantino'),
        'country': Country.objects.get(code='US'),
        'actors': ['Leonardo DiCaprio']
    },
    {
        'title': 'Forrest Gump',
        'required_plan': lite_plan,
        'director': Director.objects.get(name='Martin Scorsese'),
        'country': Country.objects.get(code='US'),
        'actors': ['Tom Hanks']
    }
]

print("Updating movies with enhanced data...")
for movie_data in movies_update:
    try:
        movie = Movie.objects.get(title=movie_data['title'])
        movie.required_plan = movie_data['required_plan']
        movie.director = movie_data['director']
        movie.country = movie_data['country']
        movie.save()
        
        # Add actors
        for actor_name in movie_data['actors']:
            try:
                actor = Actor.objects.get(name=actor_name)
                movie.actors.add(actor)
            except Actor.DoesNotExist:
                pass
        
        print(f"Updated movie: {movie_data['title']}")
    except Movie.DoesNotExist:
        print(f"Movie not found: {movie_data['title']}")

# Create sample series
series_data = [
    {
        'title': 'Breaking Bad',
        'description': 'Kimyo o\'qituvchisining narkotik biznesiga kirishish hikoyasi.',
        'release_year': 2008,
        'rating': 9.5,
        'required_plan': pro_plan,
        'director': Director.objects.get(name='Martin Scorsese'),
        'country': Country.objects.get(code='US'),
        'genres': ['Drama', 'Crime'],
        'is_featured': True
    },
    {
        'title': 'Stranger Things',
        'description': 'G\'alati hodisalar va parallel olamlar haqidagi serial.',
        'release_year': 2016,
        'rating': 8.7,
        'required_plan': premium_plan,
        'director': Director.objects.get(name='Christopher Nolan'),
        'country': Country.objects.get(code='US'),
        'genres': ['Sci-Fi', 'Horror'],
        'is_featured': False
    }
]

print("Creating series...")
for series_info in series_data:
    series, created = Series.objects.get_or_create(
        title=series_info['title'],
        defaults={
            'description': series_info['description'],
            'release_year': series_info['release_year'],
            'rating': series_info['rating'],
            'required_plan': series_info['required_plan'],
            'director': series_info['director'],
            'country': series_info['country'],
            'is_featured': series_info['is_featured'],
            'poster': f'series_posters/{series_info["title"].lower().replace(" ", "_")}.jpg',
            'backdrop': f'series_backdrops/{series_info["title"].lower().replace(" ", "_")}.jpg',
        }
    )
    
    if created:
        # Add genres
        for genre_name in series_info['genres']:
            genre, _ = Genre.objects.get_or_create(name=genre_name)
            series.genres.add(genre)
        
        print(f"Created series: {series_info['title']}")

# Create episodes for Breaking Bad
breaking_bad = Series.objects.get(title='Breaking Bad')
episodes_data = [
    {'season': 1, 'episode_number': 1, 'title': 'Pilot', 'duration': 58},
    {'season': 1, 'episode_number': 2, 'title': 'Cat\'s in the Bag...', 'duration': 48},
    {'season': 1, 'episode_number': 3, 'title': '...And the Bag\'s in the River', 'duration': 48},
    {'season': 2, 'episode_number': 1, 'title': 'Seven Thirty-Seven', 'duration': 47},
    {'season': 2, 'episode_number': 2, 'title': 'Grilled', 'duration': 47},
]

print("Creating episodes...")
for ep_data in episodes_data:
    episode, created = Episode.objects.get_or_create(
        series=breaking_bad,
        season=ep_data['season'],
        episode_number=ep_data['episode_number'],
        defaults={
            'title': ep_data['title'],
            'description': f'Breaking Bad {ep_data["season"]}-mavsum {ep_data["episode_number"]}-qism',
            'duration': ep_data['duration'],
            'video_url': f'https://example.com/episodes/bb_s{ep_data["season"]}e{ep_data["episode_number"]}.mp4',
            'thumbnail': f'episode_thumbnails/bb_s{ep_data["season"]}e{ep_data["episode_number"]}.jpg'
        }
    )
    if created:
        print(f"Created episode: {ep_data['title']}")

print("Enhanced sample data creation completed!")
print("\nObuna rejalari:")
for plan in SubscriptionPlan.objects.all():
    print(f"- {plan.get_name_display()}: {plan.price} so'm, {plan.device_limit} qurilma")

print("\nPromokodlar:")
for promo in PromoCode.objects.filter(is_active=True):
    print(f"- {promo.code}: {promo.discount_percent}% chegirma")

print("\nAdmin user: username=admin, password=admin123")
print("Run 'python manage.py runserver' to start the development server")
