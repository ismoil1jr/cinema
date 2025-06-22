from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import uuid
import random
import string
from django.db.models.signals import post_save
from django.dispatch import receiver

class SubscriptionPlan(models.Model):
    PLAN_CHOICES = [
        ('start', 'Start'),
        ('lite', 'Lite'), 
        ('pro', 'Pro'),
        ('premium', 'Premium'),
    ]
    
    name = models.CharField(max_length=20, choices=PLAN_CHOICES, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    device_limit = models.IntegerField()
    description = models.TextField()
    features = models.JSONField(default=list)
    
    def __str__(self):
        return self.get_name_display()

class PromoCode(models.Model):
    TYPE_CHOICES = [
        ('public', 'Ommaviy'),
        ('private', 'Maxsus'),
        ('social', 'Ijtimoiy tarmoq'),
    ]
    
    PLATFORM_CHOICES = [
        ('all', 'Barcha platformalar'),
        ('telegram', 'Telegram'),
        ('instagram', 'Instagram'),
        ('facebook', 'Facebook'),
        ('youtube', 'YouTube'),
        ('tiktok', 'TikTok'),
    ]
    
    code = models.CharField(max_length=50, unique=True)
    discount_percent = models.IntegerField(default=100)
    is_active = models.BooleanField(default=True)
    usage_limit = models.IntegerField(null=True, blank=True)
    used_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    # Yangi maydonlar
    promo_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='public')
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default='all')
    description = models.TextField(blank=True, help_text="Promokod haqida qo'shimcha ma'lumot")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_promos')
    
    def __str__(self):
        return self.code
    
    def is_valid(self):
        if not self.is_active:
            return False
        if self.usage_limit and self.used_count >= self.usage_limit:
            return False
        if self.expires_at and timezone.now() > self.expires_at:
            return False
        return True
    
    def get_remaining_uses(self):
        if not self.usage_limit:
            return "Cheksiz"
        return max(0, self.usage_limit - self.used_count)
    
    @staticmethod
    def generate_code(length=8, prefix=''):
        """Tasodifiy promokod yaratish"""
        chars = string.ascii_uppercase + string.digits
        code = prefix + ''.join(random.choice(chars) for _ in range(length))
        return code

class PromoCodeUse(models.Model):
    """Promokod ishlatilishi haqida ma'lumot"""
    promo_code = models.ForeignKey(PromoCode, on_delete=models.CASCADE, related_name='uses')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    used_at = models.DateTimeField(auto_now_add=True)
    subscription_request = models.ForeignKey('SubscriptionRequest', on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        unique_together = ['promo_code', 'user']
        verbose_name = "Promokod ishlatilishi"
        verbose_name_plural = "Promokod ishlatilishlari"
    
    def __str__(self):
        return f"{self.user.username} - {self.promo_code.code}"

class Country(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=3)
    
    def __str__(self):
        return self.name

class Actor(models.Model):
    name = models.CharField(max_length=200)
    biography = models.TextField(blank=True)
    birth_date = models.DateField(null=True, blank=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True)
    photo = models.ImageField(upload_to='actors/', blank=True)
    
    def __str__(self):
        return self.name

class Director(models.Model):
    name = models.CharField(max_length=200)
    biography = models.TextField(blank=True)
    birth_date = models.DateField(null=True, blank=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True)
    photo = models.ImageField(upload_to='directors/', blank=True)
    
    def __str__(self):
        return self.name

class Genre(models.Model):
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name

class Movie(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.IntegerField()
    duration = models.IntegerField()  # in minutes
    rating = models.FloatField(default=0.0)
    poster = models.ImageField(upload_to='posters/')
    backdrop = models.ImageField(upload_to='backdrops/')
    trailer_url = models.URLField(blank=True)
    video_post = models.FileField()
    genres = models.ManyToManyField(Genre)
    actors = models.ManyToManyField(Actor, blank=True)
    director = models.ForeignKey(Director, on_delete=models.SET_NULL, null=True, blank=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True)
    required_plan = models.ForeignKey(SubscriptionPlan, on_delete=models.SET_NULL, null=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title
    
    def can_user_watch(self, user):
        if not user.is_authenticated:
            return False
        
        profile = user.userprofile
        if not profile.has_active_subscription():
            return False
            
        user_plan = profile.subscription_plan
        required_plan = self.required_plan
        
        if not required_plan:
            return True
            
        plan_hierarchy = {'start': 1, 'lite': 2, 'pro': 3, 'premium': 4}
        return plan_hierarchy.get(user_plan.name, 0) >= plan_hierarchy.get(required_plan.name, 0)

class Series(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    release_year = models.IntegerField()
    rating = models.FloatField(default=0.0)
    poster = models.ImageField(upload_to='series_posters/')
    backdrop = models.ImageField(upload_to='series_backdrops/')
    genres = models.ManyToManyField(Genre)
    actors = models.ManyToManyField(Actor, blank=True)
    director = models.ForeignKey(Director, on_delete=models.SET_NULL, null=True, blank=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True)
    required_plan = models.ForeignKey(SubscriptionPlan, on_delete=models.SET_NULL, null=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title
    
    @property
    def total_episodes(self):
        return self.episodes.count()
    
    @property
    def seasons_count(self):
        return self.episodes.values('season').distinct().count()

class Episode(models.Model):
    series = models.ForeignKey(Series, related_name='episodes', on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    season = models.IntegerField()
    episode_number = models.IntegerField()
    duration = models.IntegerField()  # in minutes
    video_post = models.FileField()
    thumbnail = models.ImageField(upload_to='episode_thumbnails/', blank=True)
    
    class Meta:
        unique_together = ['series', 'season', 'episode_number']
        ordering = ['season', 'episode_number']
    
    def __str__(self):
        return f"{self.series.title} - S{self.season}E{self.episode_number}: {self.title}"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to='avatars/', blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    subscription_plan = models.ForeignKey(SubscriptionPlan, on_delete=models.SET_NULL, null=True, blank=True)
    subscription_start = models.DateTimeField(null=True, blank=True)
    subscription_end = models.DateTimeField(null=True, blank=True)
    active_devices = models.IntegerField(default=0)
    watchlist = models.ManyToManyField(Movie, blank=True)
    series_watchlist = models.ManyToManyField(Series, blank=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def has_active_subscription(self):
        if not self.subscription_plan or not self.subscription_end:
            return False
        return timezone.now() < self.subscription_end
    
    def can_add_device(self):
        if not self.subscription_plan:
            return False
        return self.active_devices < self.subscription_plan.device_limit

# Signal to create UserProfile when User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        try:
            start_plan = SubscriptionPlan.objects.get(name='start')
            UserProfile.objects.create(
                user=instance,
                subscription_plan=start_plan,
                subscription_start=timezone.now(),
                subscription_end=timezone.now() + timedelta(days=30)
            )
        except SubscriptionPlan.DoesNotExist:
            # Agar Start plan mavjud bo'lmasa, plansiz profil yaratamiz
            UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    try:
        instance.userprofile.save()
    except UserProfile.DoesNotExist:
        # Agar profil mavjud bo'lmasa, yangi yaratamiz
        try:
            start_plan = SubscriptionPlan.objects.get(name='start')
            UserProfile.objects.create(
                user=instance,
                subscription_plan=start_plan,
                subscription_start=timezone.now(),
                subscription_end=timezone.now() + timedelta(days=30)
            )
        except SubscriptionPlan.DoesNotExist:
            UserProfile.objects.create(user=instance)

class UserSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session_key = models.CharField(max_length=40)
    device_info = models.CharField(max_length=200)
    ip_address = models.GenericIPAddressField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

class WatchHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, null=True, blank=True)
    episode = models.ForeignKey(Episode, on_delete=models.CASCADE, null=True, blank=True)
    watched_at = models.DateTimeField(auto_now_add=True)
    progress = models.IntegerField(default=0)  # in seconds
    completed = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-watched_at']

class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, null=True, blank=True)
    series = models.ForeignKey(Series, on_delete=models.CASCADE, null=True, blank=True)
    content = models.TextField()
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        content_title = self.movie.title if self.movie else self.series.title
        return f"{self.user.username} - {content_title}"

class SubscriptionRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Kutilmoqda'),
        ('approved', 'Tasdiqlangan'),
        ('rejected', 'Rad etilgan'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.CASCADE)
    promo_code = models.ForeignKey(PromoCode, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.plan.name} - {self.status}"
