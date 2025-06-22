# Sample data creation script for KinoBox.uz
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kinobox.settings')
django.setup()

from movies.models import Movie, Genre, UserProfile
from django.contrib.auth.models import User

# Create genres
genres_data = [
    'Action', 'Comedy', 'Drama', 'Horror', 'Romance', 
    'Thriller', 'Sci-Fi', 'Fantasy', 'Adventure', 'Crime'
]

print("Creating genres...")
for genre_name in genres_data:
    genre, created = Genre.objects.get_or_create(name=genre_name)
    if created:
        print(f"Created genre: {genre_name}")

# Create sample movies
movies_data = [
    {
        'title': 'Avengers: Endgame',
        'description': 'Dunyoni qutqarish uchun qahramonlarning so\'nggi kurashi. Marvel kinouniversumining eng katta voqeasi.',
        'release_year': 2019,
        'duration': 181,
        'rating': 8.4,
        'genres': ['Action', 'Adventure', 'Sci-Fi'],
        'is_featured': True
    },
    {
        'title': 'The Dark Knight',
        'description': 'Batman va Joker o\'rtasidagi epik kurash. Gotham shahrining taqdiri xavf ostida.',
        'release_year': 2008,
        'duration': 152,
        'rating': 9.0,
        'genres': ['Action', 'Crime', 'Drama'],
        'is_featured': False
    },
    {
        'title': 'Inception',
        'description': 'Tushlar ichidagi tushlar. Aql va haqiqat o\'rtasidagi chegara yo\'qoladi.',
        'release_year': 2010,
        'duration': 148,
        'rating': 8.8,
        'genres': ['Sci-Fi', 'Thriller'],
        'is_featured': False
    },
    {
        'title': 'The Shawshank Redemption',
        'description': 'Umid va do\'stlik haqidagi eng ta\'sirli hikoya. Qamoqxona orqasidagi hayot.',
        'release_year': 1994,
        'duration': 142,
        'rating': 9.3,
        'genres': ['Drama'],
        'is_featured': False
    },
    {
        'title': 'Pulp Fiction',
        'description': 'Quentin Tarantino\'ning eng mashhur asari. Bir nechta hikoyaning kesishishi.',
        'release_year': 1994,
        'duration': 154,
        'rating': 8.9,
        'genres': ['Crime', 'Drama'],
        'is_featured': False
    },
    {
        'title': 'The Matrix',
        'description': 'Haqiqat nima? Virtual dunyo va real hayot o\'rtasidagi kurash.',
        'release_year': 1999,
        'duration': 136,
        'rating': 8.7,
        'genres': ['Action', 'Sci-Fi'],
        'is_featured': False
    },
    {
        'title': 'Forrest Gump',
        'description': 'Oddiy odamning g\'ayrioddiy hayoti. Sevgi, do\'stlik va hayotning ma\'nosi.',
        'release_year': 1994,
        'duration': 142,
        'rating': 8.8,
        'genres': ['Drama', 'Romance'],
        'is_featured': False
    },
    {
        'title': 'The Godfather',
        'description': 'Mafia oilasining epik hikoyasi. Kuch, oila va sadoqat.',
        'release_year': 1972,
        'duration': 175,
        'rating': 9.2,
        'genres': ['Crime', 'Drama'],
        'is_featured': False
    },
    {
        'title': 'Interstellar',
        'description': 'Koinot bo\'ylab sayohat. Vaqt, fazо va sevgi haqida.',
        'release_year': 2014,
        'duration': 169,
        'rating': 8.6,
        'genres': ['Sci-Fi', 'Drama', 'Adventure'],
        'is_featured': False
    },
    {
        'title': 'The Lion King',
        'description': 'Simba sherining o\'sish hikoyasi. Oila, mas\'uliyat va o\'z o\'rnini topish.',
        'release_year': 1994,
        'duration': 88,
        'rating': 8.5,
        'genres': ['Adventure', 'Drama', 'Fantasy'],
        'is_featured': False
    }
]

print("Creating movies...")
for movie_data in movies_data:
    movie, created = Movie.objects.get_or_create(
        title=movie_data['title'],
        defaults={
            'description': movie_data['description'],
            'release_year': movie_data['release_year'],
            'duration': movie_data['duration'],
            'rating': movie_data['rating'],
            'is_featured': movie_data['is_featured'],
            # Note: You'll need to add actual image files for posters and backdrops
            'poster': f'posters/{movie_data["title"].lower().replace(" ", "_")}.jpg',
            'backdrop': f'backdrops/{movie_data["title"].lower().replace(" ", "_")}.jpg',
        }
    )
    
    if created:
        # Add genres to movie
        for genre_name in movie_data['genres']:
            genre = Genre.objects.get(name=genre_name)
            movie.genres.add(genre)
        
        print(f"Created movie: {movie_data['title']}")

# Create admin user
print("Creating admin user...")
admin_user, created = User.objects.get_or_create(
    username='admin',
    defaults={
        'email': 'admin@kinobox.uz',
        'is_staff': True,
        'is_superuser': True
    }
)

if created:
    admin_user.set_password('admin123')
    admin_user.save()
    UserProfile.objects.create(user=admin_user)
    print("Admin user created: username=admin, password=admin123")

print("Sample data creation completed!")
print("Run 'python manage.py runserver' to start the development server")
