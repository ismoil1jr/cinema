from django.contrib import admin
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.urls import path
from django.shortcuts import render, redirect
from django.template.response import TemplateResponse
from django.contrib import messages
import csv, json
from django import forms
from .models import *

# SubscriptionPlan uchun maxsus form
class SubscriptionPlanForm(forms.ModelForm):
    features_text = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 5}),
        help_text='Har bir xususiyatni yangi qatorda yozing. Masalan: "4K sifat", "Cheksiz filmlar"',
        required=False,
        label='Xususiyatlar'
    )
    
    class Meta:
        model = SubscriptionPlan
        fields = ['name', 'price', 'device_limit', 'description', 'features_text']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        instance = kwargs.get('instance')
        
        # Agar mavjud obyekt bo'lsa, features ni text ga o'giramiz
        if instance and instance.features:
            self.fields['features_text'].initial = '\n'.join(instance.features)
    
    def clean(self):
        cleaned_data = super().clean()
        features_text = cleaned_data.get('features_text', '')
        
        # Text ni list ga o'giramiz
        if features_text:
            features_list = [line.strip() for line in features_text.split('\n') if line.strip()]
            cleaned_data['features'] = features_list
        else:
            cleaned_data['features'] = []
        
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        
        # features_text dan features ni o'rnatamiz
        features_text = self.cleaned_data.get('features_text', '')
        if features_text:
            instance.features = [line.strip() for line in features_text.split('\n') if line.strip()]
        else:
            instance.features = []
        
        if commit:
            instance.save()
        
        return instance

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ['title', 'release_year', 'rating', 'required_plan', 'is_featured', 'created_at']
    list_filter = ['genres', 'release_year', 'is_featured', 'required_plan', 'country']
    search_fields = ['title', 'description']
    filter_horizontal = ['genres', 'actors']
    list_editable = ['is_featured', 'required_plan']
    ordering = ['-created_at']

@admin.register(Series)
class SeriesAdmin(admin.ModelAdmin):
    list_display = ['title', 'release_year', 'rating', 'required_plan', 'total_episodes', 'is_featured']
    list_filter = ['genres', 'release_year', 'is_featured', 'required_plan', 'country']
    search_fields = ['title', 'description']
    filter_horizontal = ['genres', 'actors']
    list_editable = ['is_featured', 'required_plan']

@admin.register(Episode)
class EpisodeAdmin(admin.ModelAdmin):
    list_display = ['series', 'season', 'episode_number', 'title', 'duration']
    list_filter = ['series', 'season']
    search_fields = ['title', 'series__title']
    ordering = ['series', 'season', 'episode_number']

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(Actor)
class ActorAdmin(admin.ModelAdmin):
    list_display = ['name', 'country', 'birth_date']
    list_filter = ['country']
    search_fields = ['name', 'biography']

@admin.register(Director)
class DirectorAdmin(admin.ModelAdmin):
    list_display = ['name', 'country', 'birth_date']
    list_filter = ['country']
    search_fields = ['name', 'biography']

@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']
    search_fields = ['name', 'code']

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    form = SubscriptionPlanForm
    list_display = ['name', 'price', 'device_limit', 'get_features_display', 'description']
    list_editable = ['price', 'device_limit']
    search_fields = ['name', 'description']
    
    def get_features_display(self, obj):
        if obj.features:
            return ', '.join(obj.features[:3]) + ('...' if len(obj.features) > 3 else '')
        return '-'
    get_features_display.short_description = 'Xususiyatlar'
    
    def get_exclude(self, request, obj=None):
        # features maydonini formdan chiqarib tashlaymiz, chunki uni features_text orqali boshqaramiz
        return ['features']

class PromoCodeUseInline(admin.TabularInline):
    model = PromoCodeUse
    extra = 0
    readonly_fields = ['user', 'used_at', 'subscription_request']
    can_delete = False

@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_percent', 'promo_type', 'platform', 'used_count', 'get_remaining_uses', 'is_active', 'expires_at']
    list_filter = ['is_active', 'promo_type', 'platform', 'created_at', 'expires_at']
    list_editable = ['is_active', 'discount_percent']
    search_fields = ['code', 'description']
    readonly_fields = ['created_at', 'created_by', 'used_count']
    inlines = [PromoCodeUseInline]
    actions = ['export_to_csv', 'deactivate_codes', 'generate_bulk_codes']
    
    fieldsets = (
        ('Asosiy ma\'lumotlar', {
            'fields': ('code', 'discount_percent', 'is_active', 'description')
        }),
        ('Cheklovlar', {
            'fields': ('usage_limit', 'used_count', 'expires_at')
        }),
        ('Kategoriya', {
            'fields': ('promo_type', 'platform')
        }),
        ('Qo\'shimcha ma\'lumotlar', {
            'fields': ('created_at', 'created_by'),
            'classes': ('collapse',)
        }),
    )
    
    def get_remaining_uses(self, obj):
        return obj.get_remaining_uses()
    get_remaining_uses.short_description = 'Qolgan foydalanishlar'
    
    def save_model(self, request, obj, form, change):
        if not change:  # Yangi obyekt yaratilayotgan bo'lsa
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
    
    def export_to_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="promokodlar.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Kod', 'Chegirma %', 'Turi', 'Platforma', 'Ishlatilgan', 'Limit', 'Faol', 'Yaratilgan', 'Muddati'])
        
        for promo in queryset:
            writer.writerow([
                promo.code,
                promo.discount_percent,
                promo.get_promo_type_display(),
                promo.get_platform_display(),
                promo.used_count,
                promo.usage_limit or 'Cheksiz',
                'Ha' if promo.is_active else 'Yo\'q',
                promo.created_at.strftime('%Y-%m-%d'),
                promo.expires_at.strftime('%Y-%m-%d') if promo.expires_at else 'Muddatsiz'
            ])
        
        return response
    export_to_csv.short_description = 'Tanlangan promokodlarni CSV formatida yuklab olish'
    
    def deactivate_codes(self, request, queryset):
        updated = queryset.update(is_active=False)
        messages.success(request, f'{updated} ta promokod o\'chirildi.')
    deactivate_codes.short_description = 'Tanlangan promokodlarni o\'chirish'
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('generate-bulk-codes/', self.admin_site.admin_view(self.generate_bulk_codes_view), name='generate_bulk_codes'),
        ]
        return custom_urls + urls
    
    def generate_bulk_codes_view(self, request):
        if request.method == 'POST':
            prefix = request.POST.get('prefix', '')
            count = int(request.POST.get('count', 10))
            discount = int(request.POST.get('discount', 100))
            promo_type = request.POST.get('promo_type', 'public')
            platform = request.POST.get('platform', 'all')
            usage_limit = request.POST.get('usage_limit')
            expires_days = request.POST.get('expires_days')
            
            if usage_limit:
                usage_limit = int(usage_limit)
            else:
                usage_limit = None
                
            expires_at = None
            if expires_days:
                expires_at = timezone.now() + timedelta(days=int(expires_days))
            
            codes_created = 0
            for _ in range(count):
                code = PromoCode.generate_code(prefix=prefix)
                try:
                    PromoCode.objects.create(
                        code=code,
                        discount_percent=discount,
                        promo_type=promo_type,
                        platform=platform,
                        usage_limit=usage_limit,
                        expires_at=expires_at,
                        created_by=request.user,
                        description=f"Ommaviy yaratilgan promokod ({timezone.now().strftime('%Y-%m-%d')})"
                    )
                    codes_created += 1
                except:
                    # Agar kod allaqachon mavjud bo'lsa, o'tkazib yuboramiz
                    pass
            
            messages.success(request, f'{codes_created} ta yangi promokod yaratildi.')
            return redirect('admin:movies_promocode_changelist')
        
        context = {
            'title': 'Ommaviy promokodlar yaratish',
            'promo_types': PromoCode.TYPE_CHOICES,
            'platforms': PromoCode.PLATFORM_CHOICES,
        }
        return TemplateResponse(request, 'admin/generate_bulk_codes.html', context)
    
    def generate_bulk_codes(self, request, queryset):
        return redirect('admin:generate_bulk_codes')
    generate_bulk_codes.short_description = 'Ommaviy promokodlar yaratish'

@admin.register(PromoCodeUse)
class PromoCodeUseAdmin(admin.ModelAdmin):
    list_display = ['user', 'promo_code', 'used_at']
    list_filter = ['used_at', 'promo_code']
    search_fields = ['user__username', 'promo_code__code']
    readonly_fields = ['user', 'promo_code', 'used_at', 'subscription_request']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'subscription_plan', 'subscription_end', 'active_devices', 'has_active_subscription', 'is_subscription_active']
    list_filter = ['subscription_plan', 'subscription_end']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['has_active_subscription']
    actions = [
        # Obuna berish actions
        'give_premium_1_month', 'give_pro_1_month', 'give_lite_1_month', 'give_start_1_month',
        # Obuna uzaytirish actions
        'extend_subscription_1_month', 'extend_subscription_3_months', 'extend_subscription_6_months', 'extend_subscription_1_year',
        # Obuna boshqarish actions
        'activate_subscription', 'deactivate_subscription', 'remove_subscription',
        # Maxsus actions
        'reset_devices', 'give_free_premium_week'
    ]
    
    def has_active_subscription(self, obj):
        return obj.has_active_subscription()
    has_active_subscription.boolean = True
    has_active_subscription.short_description = 'Faol obuna'
    
    def is_subscription_active(self, obj):
        """Obuna faol yoki faol emasligini ko'rsatadi"""
        if not obj.subscription_end:
            return False
        return obj.subscription_end > timezone.now()
    is_subscription_active.boolean = True
    is_subscription_active.short_description = 'Obuna holati'
    
    # OBUNA BERISH ACTIONS
    def give_premium_1_month(self, request, queryset):
        try:
            premium_plan = SubscriptionPlan.objects.get(name='premium')
            count = 0
            for profile in queryset:
                profile.subscription_plan = premium_plan
                profile.subscription_start = timezone.now()
                profile.subscription_end = timezone.now() + timedelta(days=30)
                profile.save()
                count += 1
            self.message_user(request, f'✅ {count} ta foydalanuvchiga Premium reja (1 oy) berildi.')
        except SubscriptionPlan.DoesNotExist:
            self.message_user(request, '❌ Premium reja mavjud emas! Avval SubscriptionPlan yarating.', level=messages.ERROR)
    give_premium_1_month.short_description = '🎯 Premium reja berish (1 oy)'
    
    def give_pro_1_month(self, request, queryset):
        try:
            pro_plan = SubscriptionPlan.objects.get(name='pro')
            count = 0
            for profile in queryset:
                profile.subscription_plan = pro_plan
                profile.subscription_start = timezone.now()
                profile.subscription_end = timezone.now() + timedelta(days=30)
                profile.save()
                count += 1
            self.message_user(request, f'✅ {count} ta foydalanuvchiga Pro reja (1 oy) berildi.')
        except SubscriptionPlan.DoesNotExist:
            self.message_user(request, '❌ Pro reja mavjud emas! Avval SubscriptionPlan yarating.', level=messages.ERROR)
    give_pro_1_month.short_description = '🎯 Pro reja berish (1 oy)'
    
    def give_lite_1_month(self, request, queryset):
        try:
            lite_plan = SubscriptionPlan.objects.get(name='lite')
            count = 0
            for profile in queryset:
                profile.subscription_plan = lite_plan
                profile.subscription_start = timezone.now()
                profile.subscription_end = timezone.now() + timedelta(days=30)
                profile.save()
                count += 1
            self.message_user(request, f'✅ {count} ta foydalanuvchiga Lite reja (1 oy) berildi.')
        except SubscriptionPlan.DoesNotExist:
            self.message_user(request, '❌ Lite reja mavjud emas! Avval SubscriptionPlan yarating.', level=messages.ERROR)
    give_lite_1_month.short_description = '🎯 Lite reja berish (1 oy)'
    
    def give_start_1_month(self, request, queryset):
        try:
            start_plan = SubscriptionPlan.objects.get(name='start')
            count = 0
            for profile in queryset:
                profile.subscription_plan = start_plan
                profile.subscription_start = timezone.now()
                profile.subscription_end = timezone.now() + timedelta(days=30)
                profile.save()
                count += 1
            self.message_user(request, f'✅ {count} ta foydalanuvchiga Start reja (1 oy) berildi.')
        except SubscriptionPlan.DoesNotExist:
            self.message_user(request, '❌ Start reja mavjud emas! Avval SubscriptionPlan yarating.', level=messages.ERROR)
    give_start_1_month.short_description = '🎯 Start reja berish (1 oy)'
    
    # OBUNA UZAYTIRISH ACTIONS
    def extend_subscription_1_month(self, request, queryset):
        count = 0
        for profile in queryset:
            if profile.subscription_end:
                if profile.subscription_end > timezone.now():
                    # Agar obuna hali faol bo'lsa, oxiriga qo'shamiz
                    profile.subscription_end += timedelta(days=30)
                else:
                    # Agar obuna tugagan bo'lsa, hozirdan boshlaymiz
                    profile.subscription_end = timezone.now() + timedelta(days=30)
                profile.save()
                count += 1
        self.message_user(request, f'✅ {count} ta foydalanuvchining obunasi 1 oyga uzaytirildi.')
    extend_subscription_1_month.short_description = '⏰ Obunani 1 oyga uzaytirish'
    
    def extend_subscription_3_months(self, request, queryset):
        count = 0
        for profile in queryset:
            if profile.subscription_end:
                if profile.subscription_end > timezone.now():
                    profile.subscription_end += timedelta(days=90)
                else:
                    profile.subscription_end = timezone.now() + timedelta(days=90)
                profile.save()
                count += 1
        self.message_user(request, f'✅ {count} ta foydalanuvchining obunasi 3 oyga uzaytirildi.')
    extend_subscription_3_months.short_description = '⏰ Obunani 3 oyga uzaytirish'
    
    def extend_subscription_6_months(self, request, queryset):
        count = 0
        for profile in queryset:
            if profile.subscription_end:
                if profile.subscription_end > timezone.now():
                    profile.subscription_end += timedelta(days=180)
                else:
                    profile.subscription_end = timezone.now() + timedelta(days=180)
                profile.save()
                count += 1
        self.message_user(request, f'✅ {count} ta foydalanuvchining obunasi 6 oyga uzaytirildi.')
    extend_subscription_6_months.short_description = '⏰ Obunani 6 oyga uzaytirish'
    
    def extend_subscription_1_year(self, request, queryset):
        count = 0
        for profile in queryset:
            if profile.subscription_end:
                if profile.subscription_end > timezone.now():
                    profile.subscription_end += timedelta(days=365)
                else:
                    profile.subscription_end = timezone.now() + timedelta(days=365)
                profile.save()
                count += 1
        self.message_user(request, f'✅ {count} ta foydalanuvchining obunasi 1 yilga uzaytirildi.')
    extend_subscription_1_year.short_description = '⏰ Obunani 1 yilga uzaytirish'
    
    # OBUNA BOSHQARISH ACTIONS
    def activate_subscription(self, request, queryset):
        """Obunani faollashtirish"""
        count = 0
        for profile in queryset:
            if profile.subscription_plan:
                # Agar obuna tugagan bo'lsa, yangi muddat beramiz
                if not profile.subscription_end or profile.subscription_end < timezone.now():
                    profile.subscription_start = timezone.now()
                    profile.subscription_end = timezone.now() + timedelta(days=30)
                    profile.save()
                    count += 1
        self.message_user(request, f'✅ {count} ta foydalanuvchining obunasi faollashtirildi.')
    activate_subscription.short_description = '✅ Obunani faollashtirish'
    
    def deactivate_subscription(self, request, queryset):
        """Obunani o'chirish"""
        count = 0
        for profile in queryset:
            if profile.has_active_subscription():
                # Obuna muddatini o'tgan qilib qo'yamiz
                profile.subscription_end = timezone.now() - timedelta(days=1)
                profile.save()
                count += 1
        self.message_user(request, f'❌ {count} ta foydalanuvchining obunasi o\'chirildi.')
    deactivate_subscription.short_description = '❌ Obunani o\'chirish'
    
    def remove_subscription(self, request, queryset):
        try:
            start_plan = SubscriptionPlan.objects.get(name='start')
            count = 0
            for profile in queryset:
                profile.subscription_plan = start_plan
                profile.subscription_start = timezone.now()
                profile.subscription_end = timezone.now() + timedelta(days=1)  # 1 kun
                profile.save()
                count += 1
            self.message_user(request, f'🗑️ {count} ta foydalanuvchining obunasi olib qoyildi.')
        except SubscriptionPlan.DoesNotExist:
            self.message_user(request, '❌ Start reja mavjud emas! Avval SubscriptionPlan yarating.', level=messages.ERROR)
    remove_subscription.short_description = '🗑️ Obunani olib qoyish'
    
    # MAXSUS ACTIONS
    def reset_devices(self, request, queryset):
        """Faol qurilmalar sonini nolga tushirish"""
        count = 0
        for profile in queryset:
            profile.active_devices = 0
            profile.save()
            count += 1
        self.message_user(request, f'🔄 {count} ta foydalanuvchining faol qurilmalari nolga tushirildi.')
    reset_devices.short_description = '🔄 Faol qurilmalarni nolga tushirish'
    
    def give_free_premium_week(self, request, queryset):
        """Bepul Premium hafta berish"""
        try:
            premium_plan = SubscriptionPlan.objects.get(name='premium')
            count = 0
            for profile in queryset:
                profile.subscription_plan = premium_plan
                profile.subscription_start = timezone.now()
                if profile.subscription_end and profile.subscription_end > timezone.now():
                    # Agar faol obuna bo'lsa, oxiriga qo'shamiz
                    profile.subscription_end += timedelta(days=7)
                else:
                    # Agar obuna yo'q bo'lsa, yangi berامiz
                    profile.subscription_end = timezone.now() + timedelta(days=7)
                profile.save()
                count += 1
            self.message_user(request, f'🎁 {count} ta foydalanuvchiga bepul Premium hafta berildi.')
        except SubscriptionPlan.DoesNotExist:
            self.message_user(request, '❌ Premium reja mavjud emas!', level=messages.ERROR)
    give_free_premium_week.short_description = '🎁 Bepul Premium hafta berish'

@admin.register(SubscriptionRequest)
class SubscriptionRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'plan', 'status', 'promo_code', 'created_at', 'processed_at']
    list_filter = ['status', 'plan', 'created_at']
    search_fields = ['user__username', 'user__email', 'message']
    actions = ['approve_subscription', 'reject_subscription', 'approve_with_premium', 'approve_with_pro', 'approve_with_lite']
    readonly_fields = ['created_at']
    
    def approve_subscription(self, request, queryset):
        count = 0
        for sub_request in queryset.filter(status='pending'):
            # Update user subscription
            profile, created = UserProfile.objects.get_or_create(user=sub_request.user)
            profile.subscription_plan = sub_request.plan
            profile.subscription_start = timezone.now()
            
            # Calculate end date (1 month)
            if sub_request.promo_code and sub_request.promo_code.discount_percent == 100:
                # Free month with promo code
                profile.subscription_end = timezone.now() + timedelta(days=30)
                
                # Promokod ishlatilganini qayd qilish
                PromoCodeUse.objects.get_or_create(
                    promo_code=sub_request.promo_code,
                    user=sub_request.user,
                    defaults={'subscription_request': sub_request}
                )
                
                # Promokod ishlatilgan sonini oshirish
                sub_request.promo_code.used_count += 1
                sub_request.promo_code.save()
            else:
                profile.subscription_end = timezone.now() + timedelta(days=30)
            
            profile.save()
            
            # Update request status
            sub_request.status = 'approved'
            sub_request.processed_at = timezone.now()
            sub_request.save()
            count += 1
        
        self.message_user(request, f'{count} ta obuna so\'rovi tasdiqlandi.')
    approve_subscription.short_description = 'Tanlangan so\'rovlarni tasdiqlash'
    
    def approve_with_premium(self, request, queryset):
        try:
            premium_plan = SubscriptionPlan.objects.get(name='premium')
            count = 0
            for sub_request in queryset.filter(status='pending'):
                profile, created = UserProfile.objects.get_or_create(user=sub_request.user)
                profile.subscription_plan = premium_plan
                profile.subscription_start = timezone.now()
                profile.subscription_end = timezone.now() + timedelta(days=30)
                profile.save()
                
                # Promokod ishlatilganini qayd qilish
                if sub_request.promo_code:
                    PromoCodeUse.objects.get_or_create(
                        promo_code=sub_request.promo_code,
                        user=sub_request.user,
                        defaults={'subscription_request': sub_request}
                    )
                    
                    # Promokod ishlatilgan sonini oshirish
                    sub_request.promo_code.used_count += 1
                    sub_request.promo_code.save()
                
                sub_request.status = 'approved'
                sub_request.processed_at = timezone.now()
                sub_request.save()
                count += 1
            
            self.message_user(request, f'{count} ta foydalanuvchiga Premium reja berildi.')
        except SubscriptionPlan.DoesNotExist:
            self.message_user(request, 'Premium reja mavjud emas!', level=messages.ERROR)
    approve_with_premium.short_description = 'Premium reja bilan tasdiqlash'
    
    def approve_with_pro(self, request, queryset):
        try:
            pro_plan = SubscriptionPlan.objects.get(name='pro')
            count = 0
            for sub_request in queryset.filter(status='pending'):
                profile, created = UserProfile.objects.get_or_create(user=sub_request.user)
                profile.subscription_plan = pro_plan
                profile.subscription_start = timezone.now()
                profile.subscription_end = timezone.now() + timedelta(days=30)
                profile.save()
                
                # Promokod ishlatilganini qayd qilish
                if sub_request.promo_code:
                    PromoCodeUse.objects.get_or_create(
                        promo_code=sub_request.promo_code,
                        user=sub_request.user,
                        defaults={'subscription_request': sub_request}
                    )
                    
                    # Promokod ishlatilgan sonini oshirish
                    sub_request.promo_code.used_count += 1
                    sub_request.promo_code.save()
                
                sub_request.status = 'approved'
                sub_request.processed_at = timezone.now()
                sub_request.save()
                count += 1
            
            self.message_user(request, f'{count} ta foydalanuvchiga Pro reja berildi.')
        except SubscriptionPlan.DoesNotExist:
            self.message_user(request, 'Pro reja mavjud emas!', level=messages.ERROR)
    approve_with_pro.short_description = 'Pro reja bilan tasdiqlash'
    
    def approve_with_lite(self, request, queryset):
        try:
            lite_plan = SubscriptionPlan.objects.get(name='lite')
            count = 0
            for sub_request in queryset.filter(status='pending'):
                profile, created = UserProfile.objects.get_or_create(user=sub_request.user)
                profile.subscription_plan = lite_plan
                profile.subscription_start = timezone.now()
                profile.subscription_end = timezone.now() + timedelta(days=30)
                profile.save()
                
                # Promokod ishlatilganini qayd qilish
                if sub_request.promo_code:
                    PromoCodeUse.objects.get_or_create(
                        promo_code=sub_request.promo_code,
                        user=sub_request.user,
                        defaults={'subscription_request': sub_request}
                    )
                    
                    # Promokod ishlatilgan sonini oshirish
                    sub_request.promo_code.used_count += 1
                    sub_request.promo_code.save()
                
                sub_request.status = 'approved'
                sub_request.processed_at = timezone.now()
                sub_request.save()
                count += 1
            
            self.message_user(request, f'{count} ta foydalanuvchiga Lite reja berildi.')
        except SubscriptionPlan.DoesNotExist:
            self.message_user(request, 'Lite reja mavjud emas!', level=messages.ERROR)
    approve_with_lite.short_description = 'Lite reja bilan tasdiqlash'
    
    def reject_subscription(self, request, queryset):
        count = queryset.filter(status='pending').update(status='rejected', processed_at=timezone.now())
        self.message_user(request, f'{count} ta obuna so\'rovi rad etildi.')
    reject_subscription.short_description = 'Tanlangan so\'rovlarni rad etish'

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_content_title', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['user__username', 'content', 'movie__title', 'series__title']
    
    def get_content_title(self, obj):
        if obj.movie:
            return f"Film: {obj.movie.title}"
        elif obj.series:
            return f"Serial: {obj.series.title}"
        return "Noma'lum"
    get_content_title.short_description = 'Kontent'

@admin.register(WatchHistory)
class WatchHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_content_title', 'progress', 'completed', 'watched_at']
    list_filter = ['completed', 'watched_at']
    search_fields = ['user__username', 'movie__title', 'episode__series__title']
    
    def get_content_title(self, obj):
        if obj.movie:
            return f"Film: {obj.movie.title}"
        elif obj.episode:
            return f"Serial: {obj.episode.series.title} - S{obj.episode.season}E{obj.episode.episode_number}"
        return "Noma'lum"
    get_content_title.short_description = 'Kontent'

@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'device_info', 'ip_address', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['user__username', 'device_info', 'ip_address']
    readonly_fields = ['session_key', 'created_at']

# Admin site customization
admin.site.site_header = "KinoBox.uz Admin Panel"
admin.site.site_title = "KinoBox.uz Admin"
admin.site.index_title = "KinoBox.uz Boshqaruv Paneli"

# Custom admin actions for User model
def give_premium_subscription(modeladmin, request, queryset):
    try:
        premium_plan = SubscriptionPlan.objects.get(name='premium')
        count = 0
        for user in queryset:
            profile, created = UserProfile.objects.get_or_create(user=user)
            profile.subscription_plan = premium_plan
            profile.subscription_start = timezone.now()
            profile.subscription_end = timezone.now() + timedelta(days=30)
            profile.save()
            count += 1
        modeladmin.message_user(request, f'{count} ta foydalanuvchiga Premium obuna berildi.')
    except SubscriptionPlan.DoesNotExist:
        modeladmin.message_user(request, 'Premium reja mavjud emas! Avval SubscriptionPlan yarating.', level=messages.ERROR)

give_premium_subscription.short_description = 'Premium obuna berish (1 oy)'

def remove_user_subscription(modeladmin, request, queryset):
    try:
        start_plan = SubscriptionPlan.objects.get(name='start')
        count = 0
        for user in queryset:
            profile, created = UserProfile.objects.get_or_create(user=user)
            profile.subscription_plan = start_plan
            profile.subscription_start = timezone.now()
            profile.subscription_end = timezone.now() + timedelta(days=1)
            profile.save()
            count += 1
        modeladmin.message_user(request, f'{count} ta foydalanuvchining obunasi olib qoyildi.')
    except SubscriptionPlan.DoesNotExist:
        modeladmin.message_user(request, 'Start reja mavjud emas! Avval SubscriptionPlan yarating.', level=messages.ERROR)

remove_user_subscription.short_description = 'Obunani olib qoyish'

def activate_user_subscription(modeladmin, request, queryset):
    """Foydalanuvchi obunasini faollashtirish"""
    count = 0
    for user in queryset:
        profile, created = UserProfile.objects.get_or_create(user=user)
        if profile.subscription_plan:
            # Agar obuna tugagan bo'lsa, yangi muddat beramiz
            if not profile.subscription_end or profile.subscription_end < timezone.now():
                profile.subscription_start = timezone.now()
                profile.subscription_end = timezone.now() + timedelta(days=30)
                profile.save()
                count += 1
    modeladmin.message_user(request, f'{count} ta foydalanuvchining obunasi faollashtirildi.')

activate_user_subscription.short_description = '✅ Obunani faollashtirish'

def deactivate_user_subscription(modeladmin, request, queryset):
    """Foydalanuvchi obunasini o'chirish"""
    count = 0
    for user in queryset:
        try:
            profile = user.userprofile
            if profile.has_active_subscription():
                # Obuna muddatini o'tgan qilib qo'yamiz
                profile.subscription_end = timezone.now() - timedelta(days=1)
                profile.save()
                count += 1
        except UserProfile.DoesNotExist:
            pass
    modeladmin.message_user(request, f'{count} ta foydalanuvchining obunasi o\'chirildi.')

deactivate_user_subscription.short_description = '❌ Obunani o\'chirish'

# Add actions to User admin
from django.contrib.auth.admin import UserAdmin
UserAdmin.actions = [
    give_premium_subscription, 
    remove_user_subscription,
    activate_user_subscription,
    deactivate_user_subscription
]
