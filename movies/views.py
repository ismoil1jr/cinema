from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Count
from datetime import timedelta
from .models import *
import json

def home(request):
    # Get featured content for carousel
    featured_movies = Movie.objects.filter(is_featured=True).order_by('-created_at')[:5]
    featured_series = Series.objects.filter(is_featured=True).order_by('-created_at')[:3]
    
    # Get trending content
    trending_movies = Movie.objects.all().order_by('-rating', '-created_at')[:12]
    trending_series = Series.objects.all().order_by('-rating', '-created_at')[:12]
    
    # Get content by genre
    action_movies = Movie.objects.filter(genres__name='Action').order_by('-rating')[:12]
    comedy_movies = Movie.objects.filter(genres__name='Comedy').order_by('-rating')[:12]
    drama_movies = Movie.objects.filter(genres__name='Drama').order_by('-rating')[:12]
    
    context = {
        'featured_movies': featured_movies,
        'featured_series': featured_series,
        'trending_movies': trending_movies,
        'trending_series': trending_series,
        'action_movies': action_movies,
        'comedy_movies': comedy_movies,
        'drama_movies': drama_movies,
    }
    return render(request, 'movies/home.html', context)

def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    similar_movies = Movie.objects.filter(genres__in=movie.genres.all()).exclude(id=movie.id).distinct().order_by('-rating')[:8]
    comments = Comment.objects.filter(movie=movie).order_by('-created_at')[:10]
    
    can_watch = False
    if request.user.is_authenticated:
        # UserProfile mavjudligini tekshiramiz
        try:
            profile = request.user.userprofile
            can_watch = movie.can_user_watch(request.user)
        except:
            # Agar profil mavjud bo'lmasa, yangi profil yaratamiz
            profile = UserProfile.objects.create(user=request.user)
            # Standart Start rejasini beramiz
            try:
                start_plan = SubscriptionPlan.objects.get(name='start')
                profile.subscription_plan = start_plan
                profile.subscription_start = timezone.now()
                profile.subscription_end = timezone.now() + timedelta(days=30)
                profile.save()
                can_watch = movie.can_user_watch(request.user)
            except:
                # Agar Start rejasi mavjud bo'lmasa
                can_watch = False
    
    context = {
        'movie': movie,
        'similar_movies': similar_movies,
        'comments': comments,
        'can_watch': can_watch,
    }
    return render(request, 'movies/movie_detail.html', context)

def series_detail(request, series_id):
    series = get_object_or_404(Series, id=series_id)
    episodes = series.episodes.all().order_by('season', 'episode_number')
    seasons = episodes.values('season').distinct().order_by('season')
    comments = Comment.objects.filter(series=series).order_by('-created_at')[:10]
    similar_series = Series.objects.filter(genres__in=series.genres.all()).exclude(id=series.id).distinct().order_by('-rating')[:8]
    
    can_watch = False
    if request.user.is_authenticated:
        # UserProfile mavjudligini tekshiramiz
        try:
            profile = request.user.userprofile
            if profile.has_active_subscription():
                user_plan = profile.subscription_plan
                required_plan = series.required_plan
                if not required_plan:
                    can_watch = True
                else:
                    plan_hierarchy = {'start': 1, 'lite': 2, 'pro': 3, 'premium': 4}
                    can_watch = plan_hierarchy.get(user_plan.name, 0) >= plan_hierarchy.get(required_plan.name, 0)
        except:
            # Agar profil mavjud bo'lmasa, yangi profil yaratamiz
            profile = UserProfile.objects.create(user=request.user)
            # Standart Start rejasini beramiz
            try:
                start_plan = SubscriptionPlan.objects.get(name='start')
                profile.subscription_plan = start_plan
                profile.subscription_start = timezone.now()
                profile.subscription_end = timezone.now() + timedelta(days=30)
                profile.save()
                
                # Endi ruxsat tekshiramiz
                if not series.required_plan:
                    can_watch = True
                else:
                    plan_hierarchy = {'start': 1, 'lite': 2, 'pro': 3, 'premium': 4}
                    can_watch = plan_hierarchy.get('start', 0) >= plan_hierarchy.get(series.required_plan.name, 0)
            except:
                can_watch = False
    
    context = {
        'series': series,
        'episodes': episodes,
        'seasons': seasons,
        'comments': comments,
        'similar_series': similar_series,
        'can_watch': can_watch,
    }
    return render(request, 'movies/series_detail.html', context)

def actor_detail(request, actor_id):
    actor = get_object_or_404(Actor, id=actor_id)
    movies = Movie.objects.filter(actors=actor).order_by('-release_year')
    series = Series.objects.filter(actors=actor).order_by('-release_year')
    
    context = {
        'actor': actor,
        'movies': movies,
        'series': series,
    }
    return render(request, 'movies/actor_detail.html', context)

def browse(request):
    content_type = request.GET.get('type', 'movies')
    
    if content_type == 'series':
        content = Series.objects.all().order_by('-created_at')
    else:
        content = Movie.objects.all().order_by('-created_at')
    
    genres = Genre.objects.all().order_by('name')
    
    genre_filter = request.GET.get('genre')
    if genre_filter:
        content = content.filter(genres__name=genre_filter)
    
    context = {
        'content': content,
        'genres': genres,
        'selected_genre': genre_filter,
        'content_type': content_type,
    }
    return render(request, 'movies/browse.html', context)

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if not username or not password:
            messages.error(request, 'Foydalanuvchi nomi va parolni kiriting!')
            return render(request, 'movies/login.html')
        
        user = authenticate(request, username=username, password=password)
        if user:
            # Check device limit
            profile, created = UserProfile.objects.get_or_create(user=user)
            if profile.subscription_plan and not profile.can_add_device():
                messages.error(request, f'Qurilmalar soni chegarasi! Maksimal {profile.subscription_plan.device_limit} ta qurilma.')
                return render(request, 'movies/login.html')
            
            login(request, user)
            
            # Track device session
            device_info = request.META.get('HTTP_USER_AGENT', 'Unknown')[:200]
            ip_address = request.META.get('REMOTE_ADDR', '0.0.0.0')
            
            UserSession.objects.create(
                user=user,
                session_key=request.session.session_key,
                device_info=device_info,
                ip_address=ip_address
            )
            
            profile.active_devices += 1
            profile.save()
            
            messages.success(request, 'Muvaffaqiyatli kirdingiz!')
            return redirect('home')
        else:
            messages.error(request, 'Foydalanuvchi nomi yoki parol noto\'g\'ri!')
    
    return render(request, 'movies/login.html')

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone_number = request.POST.get('phone_number', '')
        
        # Validation
        if not username or not email or not password:
            messages.error(request, 'Barcha majburiy maydonlarni to\'ldiring!')
            return render(request, 'movies/register.html')
        
        if len(password) < 6:
            messages.error(request, 'Parol kamida 6 ta belgidan iborat bo\'lishi kerak!')
            return render(request, 'movies/register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Bu foydalanuvchi nomi band!')
            return render(request, 'movies/register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Bu email manzil ro\'yxatdan o\'tgan!')
            return render(request, 'movies/register.html')
        
        try:
            user = User.objects.create_user(username=username, email=email, password=password)
            # Give default Start plan
            start_plan = SubscriptionPlan.objects.get(name='start')
            UserProfile.objects.create(
                user=user, 
                phone_number=phone_number,
                subscription_plan=start_plan,
                subscription_start=timezone.now(),
                subscription_end=timezone.now() + timedelta(days=30)
            )
            login(request, user)
            messages.success(request, 'Ro\'yxatdan muvaffaqiyatli o\'tdingiz! Start rejasi berildi.')
            return redirect('home')
        except Exception as e:
            messages.error(request, 'Ro\'yxatdan o\'tishda xatolik yuz berdi!')
    
    return render(request, 'movies/register.html')

@login_required
def profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    watchlist = profile.watchlist.all()
    series_watchlist = profile.series_watchlist.all()
    watch_history = WatchHistory.objects.filter(user=request.user)[:20]
    user_comments = Comment.objects.filter(user=request.user)[:10]
    
    if request.method == 'POST':
        # Update profile
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
        
        profile.phone_number = request.POST.get('phone_number', profile.phone_number)
        profile.save()
        
        # Update user info
        request.user.first_name = request.POST.get('first_name', request.user.first_name)
        request.user.last_name = request.POST.get('last_name', request.user.last_name)
        request.user.email = request.POST.get('email', request.user.email)
        request.user.save()
        
        messages.success(request, 'Profil yangilandi!')
        return redirect('profile')
    
    context = {
        'profile': profile,
        'watchlist': watchlist,
        'series_watchlist': series_watchlist,
        'watch_history': watch_history,
        'user_comments': user_comments,
    }
    return render(request, 'movies/profile.html', context)

def subscription_plans(request):
    plans = SubscriptionPlan.objects.all().order_by('price')
    context = {'plans': plans}
    return render(request, 'movies/subscription_plans.html', context)

@login_required
def subscribe(request, plan_id):
    plan = get_object_or_404(SubscriptionPlan, id=plan_id)
    
    if request.method == 'POST':
        promo_code_text = request.POST.get('promo_code', '').strip()
        promo_code = None
        
        if promo_code_text:
            try:
                promo_code = PromoCode.objects.get(code=promo_code_text.upper())
                if not promo_code.is_valid():
                    if promo_code.expires_at and timezone.now() > promo_code.expires_at:
                        messages.error(request, 'Promokod muddati tugagan!')
                    elif promo_code.usage_limit and promo_code.used_count >= promo_code.usage_limit:
                        messages.error(request, 'Promokod limiti tugagan!')
                    else:
                        messages.error(request, 'Promokod faol emas!')
                    return render(request, 'movies/subscribe.html', {'plan': plan})
                
                # Foydalanuvchi bu promokodni oldin ishlatganmi?
                if PromoCodeUse.objects.filter(promo_code=promo_code, user=request.user).exists():
                    messages.error(request, 'Siz bu promokodni allaqachon ishlatgansiz!')
                    return render(request, 'movies/subscribe.html', {'plan': plan})
                
                # PROMOKOD TO'G'RI - AVTOMATIK OBUNA BERISH
                profile = request.user.userprofile
                
                # Promokod ishlatilganini belgilash
                PromoCodeUse.objects.create(
                    promo_code=promo_code,
                    user=request.user
                )
                promo_code.used_count += 1
                promo_code.save()
                
                # Obuna berish
                if promo_code.discount_percent == 100:
                    # 100% chegirma - bepul obuna
                    profile.subscription_plan = plan
                    profile.subscription_start = timezone.now()
                    profile.subscription_end = timezone.now() + timedelta(days=30)
                    profile.save()
                    
                    messages.success(request, f'🎉 Tabriklaymiz! Promokod orqali {plan.get_name_display()} rejasi 1 oyga bepul berildi!')
                    return redirect('profile')
                else:
                    # Qisman chegirma - admin bilan bog'lanish kerak
                    SubscriptionRequest.objects.create(
                        user=request.user,
                        plan=plan,
                        promo_code=promo_code,
                        message=request.POST.get('message', '')
                    )
                    
                    messages.success(request, f'Promokod qabul qilindi! {promo_code.discount_percent}% chegirma bilan obuna so\'rovi yuborildi. Admin tez orada bog\'lanadi.')
                    return redirect('profile')
                
            except PromoCode.DoesNotExist:
                messages.error(request, 'Bunday promokod mavjud emas yoki eskirgan!')
                return render(request, 'movies/subscribe.html', {'plan': plan})
        else:
            # Promokod yo'q - oddiy so'rov
            SubscriptionRequest.objects.create(
                user=request.user,
                plan=plan,
                message=request.POST.get('message', '')
            )
            
            messages.success(request, 'Obuna so\'rovi yuborildi! Admin tez orada siz bilan bog\'lanadi va to\'lov usulini tushuntiradi.')
            return redirect('profile')
    
    context = {'plan': plan}
    return render(request, 'movies/subscribe.html', context)

# API endpoints
def validate_promo_code(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            code = data.get('code', '').strip().upper()
            
            if not code:
                return JsonResponse({'valid': False, 'message': 'Promokod kiriting'})
            
            try:
                promo = PromoCode.objects.get(code=code)
                
                # Foydalanuvchi bu promokodni oldin ishlatganmi?
                if request.user.is_authenticated and PromoCodeUse.objects.filter(promo_code=promo, user=request.user).exists():
                    return JsonResponse({'valid': False, 'message': 'Siz bu promokodni allaqachon ishlatgansiz'})
                
                if promo.is_valid():
                    if promo.discount_percent == 100:
                        return JsonResponse({
                            'valid': True, 
                            'discount': promo.discount_percent,
                            'message': 'Bepul obuna! Darhol faollashadi'
                        })
                    else:
                        return JsonResponse({
                            'valid': True, 
                            'discount': promo.discount_percent,
                            'message': f'{promo.discount_percent}% chegirma!'
                        })
                else:
                    if promo.expires_at and timezone.now() > promo.expires_at:
                        return JsonResponse({'valid': False, 'message': 'Promokod muddati tugagan'})
                    elif promo.usage_limit and promo.used_count >= promo.usage_limit:
                        return JsonResponse({'valid': False, 'message': 'Promokod limiti tugagan'})
                    else:
                        return JsonResponse({'valid': False, 'message': 'Promokod faol emas'})
            except PromoCode.DoesNotExist:
                return JsonResponse({'valid': False, 'message': 'Bunday promokod mavjud emas yoki eskirgan'})
                
        except json.JSONDecodeError:
            return JsonResponse({'valid': False, 'message': 'Noto\'g\'ri ma\'lumot'})
    
    return JsonResponse({'valid': False, 'message': 'Noto\'g\'ri so\'rov'})

@login_required
def add_comment(request):
    if request.method == 'POST':
        content = request.POST.get('content')
        rating = request.POST.get('rating')
        movie_id = request.POST.get('movie_id')
        series_id = request.POST.get('series_id')
        
        if not content:
            messages.error(request, 'Sharh matnini kiriting!')
            return redirect(request.META.get('HTTP_REFERER', '/'))
        
        comment = Comment.objects.create(
            user=request.user,
            content=content,
            rating=int(rating) if rating else None
        )
        
        if movie_id:
            comment.movie = get_object_or_404(Movie, id=movie_id)
        elif series_id:
            comment.series = get_object_or_404(Series, id=series_id)
        
        comment.save()
        messages.success(request, 'Sharh qo\'shildi!')
    
    return redirect(request.META.get('HTTP_REFERER', '/'))

@login_required
def edit_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id, user=request.user)
    
    if request.method == 'POST':
        comment.content = request.POST.get('content', comment.content)
        rating = request.POST.get('rating')
        if rating:
            comment.rating = int(rating)
        comment.save()
        messages.success(request, 'Sharh yangilandi!')
    
    return redirect(request.META.get('HTTP_REFERER', '/'))

@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id, user=request.user)
    comment.delete()
    messages.success(request, 'Sharh o\'chirildi!')
    return redirect(request.META.get('HTTP_REFERER', '/'))

def search(request):
    query = request.GET.get('q', '')
    movies = []
    series = []
    actors = []
    
    if query:
        movies = Movie.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        ).order_by('-rating')[:20]
        
        series = Series.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        ).order_by('-rating')[:20]
        
        actors = Actor.objects.filter(name__icontains=query)[:10]
    
    context = {
        'query': query,
        'movies': movies,
        'series': series,
        'actors': actors,
    }
    return render(request, 'movies/search.html', context)

def logout_view(request):
    if request.user.is_authenticated:
        # Update device count
        profile = request.user.userprofile
        if profile.active_devices > 0:
            profile.active_devices -= 1
            profile.save()
        
        # Deactivate session
        UserSession.objects.filter(
            user=request.user,
            session_key=request.session.session_key
        ).update(is_active=False)
    
    logout(request)
    messages.success(request, 'Muvaffaqiyatli chiqdingiz!')
    return redirect('home')

@login_required
def movie_play(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    
    # Check if user can watch this movie
    if not movie.can_user_watch(request.user):
        messages.error(request, 'Bu filmni tomosha qilish uchun yuqori darajadagi obuna kerak!')
        return redirect('subscription_plans')
    
    # Get or create watch history
    watch_history, created = WatchHistory.objects.get_or_create(
        user=request.user,
        movie=movie,
        defaults={'progress': 0}
    )
    
    # Get similar movies
    similar_movies = Movie.objects.filter(
        genres__in=movie.genres.all()
    ).exclude(id=movie.id).distinct().order_by('-rating')[:6]
    
    context = {
        'movie': movie,
        'watch_history': watch_history,
        'similar_movies': similar_movies,
    }
    return render(request, 'movies/movie_play.html', context)

@login_required
def series_play(request, series_id):
    series = get_object_or_404(Series, id=series_id)
    
    # Check subscription
    profile = request.user.userprofile
    if not profile.has_active_subscription():
        messages.error(request, 'Seriallarni tomosha qilish uchun obuna kerak!')
        return redirect('subscription_plans')
    
    # Check plan level
    if series.required_plan:
        user_plan = profile.subscription_plan
        plan_hierarchy = {'start': 1, 'lite': 2, 'pro': 3, 'premium': 4}
        if plan_hierarchy.get(user_plan.name, 0) < plan_hierarchy.get(series.required_plan.name, 0):
            messages.error(request, 'Bu serialni tomosha qilish uchun yuqori darajadagi obuna kerak!')
            return redirect('subscription_plans')
    
    # Get first episode or continue watching
    episodes = series.episodes.all().order_by('season', 'episode_number')
    if not episodes.exists():
        messages.error(request, 'Bu serialda hali qismlar mavjud emas!')
        return redirect('series_detail', series_id=series.id)
    
    # Check if user has watch history
    last_watched = WatchHistory.objects.filter(
        user=request.user,
        episode__series=series
    ).order_by('-watched_at').first()
    
    if last_watched and not last_watched.completed:
        # Continue from last watched episode
        return redirect('episode_play', episode_id=last_watched.episode.id)
    else:
        # Start from first episode
        first_episode = episodes.first()
        return redirect('episode_play', episode_id=first_episode.id)

@login_required
def episode_play(request, episode_id):
    episode = get_object_or_404(Episode, id=episode_id)
    series = episode.series
    
    # Check subscription
    profile = request.user.userprofile
    if not profile.has_active_subscription():
        messages.error(request, 'Seriallarni tomosha qilish uchun obuna kerak!')
        return redirect('subscription_plans')
    
    # Check plan level
    if series.required_plan:
        user_plan = profile.subscription_plan
        plan_hierarchy = {'start': 1, 'lite': 2, 'pro': 3, 'premium': 4}
        if plan_hierarchy.get(user_plan.name, 0) < plan_hierarchy.get(series.required_plan.name, 0):
            messages.error(request, 'Bu serialni tomosha qilish uchun yuqori darajadagi obuna kerak!')
            return redirect('subscription_plans')
    
    # Get or create watch history
    watch_history, created = WatchHistory.objects.get_or_create(
        user=request.user,
        episode=episode,
        defaults={'progress': 0}
    )
    
    # Get all episodes for navigation
    all_episodes = series.episodes.all().order_by('season', 'episode_number')
    current_index = list(all_episodes).index(episode)
    
    # Get next and previous episodes
    next_episode = all_episodes[current_index + 1] if current_index + 1 < len(all_episodes) else None
    prev_episode = all_episodes[current_index - 1] if current_index > 0 else None
    
    # Get episodes by season
    seasons_data = {}
    for ep in all_episodes:
        if ep.season not in seasons_data:
            seasons_data[ep.season] = []
        seasons_data[ep.season].append(ep)
    
    context = {
        'episode': episode,
        'series': series,
        'watch_history': watch_history,
        'next_episode': next_episode,
        'prev_episode': prev_episode,
        'seasons_data': seasons_data,
        'current_season': episode.season,
    }
    return render(request, 'movies/episode_play.html', context)

@login_required
def update_watch_progress(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            progress = data.get('progress', 0)
            duration = data.get('duration', 0)
            movie_id = data.get('movie_id')
            episode_id = data.get('episode_id')
            
            if movie_id:
                watch_history, created = WatchHistory.objects.get_or_create(
                    user=request.user,
                    movie_id=movie_id,
                    defaults={'progress': progress}
                )
                if not created:
                    watch_history.progress = progress
                    watch_history.watched_at = timezone.now()
                    
                # Mark as completed if watched more than 90%
                if duration > 0 and (progress / duration) > 0.9:
                    watch_history.completed = True
                    
                watch_history.save()
                
            elif episode_id:
                watch_history, created = WatchHistory.objects.get_or_create(
                    user=request.user,
                    episode_id=episode_id,
                    defaults={'progress': progress}
                )
                if not created:
                    watch_history.progress = progress
                    watch_history.watched_at = timezone.now()
                    
                # Mark as completed if watched more than 90%
                if duration > 0 and (progress / duration) > 0.9:
                    watch_history.completed = True
                    
                watch_history.save()
            
            return JsonResponse({'success': True})
            
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Invalid request'})
