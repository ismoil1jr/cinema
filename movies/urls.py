from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('movie/<int:movie_id>/', views.movie_detail, name='movie_detail'),
    path('movie/<int:movie_id>/play/', views.movie_play, name='movie_play'),
    path('series/<int:series_id>/', views.series_detail, name='series_detail'),
    path('series/<int:series_id>/play/', views.series_play, name='series_play'),
    path('episode/<int:episode_id>/play/', views.episode_play, name='episode_play'),
    path('actor/<int:actor_id>/', views.actor_detail, name='actor_detail'),
    path('browse/', views.browse, name='browse'),
    path('search/', views.search, name='search'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('subscription-plans/', views.subscription_plans, name='subscription_plans'),
    path('subscribe/<int:plan_id>/', views.subscribe, name='subscribe'),
    path('add-comment/', views.add_comment, name='add_comment'),
    path('edit-comment/<int:comment_id>/', views.edit_comment, name='edit_comment'),
    path('delete-comment/<int:comment_id>/', views.delete_comment, name='delete_comment'),
    # API endpoints
    path('api/validate-promo/', views.validate_promo_code, name='validate_promo'),
    path('api/update-watch-progress/', views.update_watch_progress, name='update_watch_progress'),
]
