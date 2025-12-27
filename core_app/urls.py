from django.urls import path
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    # --- ЛЕНТА И ПОСТЫ ---
    path('', views.post_list_view, name='post_list'),
    path('following/', views.following_posts_view, name='following_posts'), # Новое: лента подписок
    path('post/new/', views.create_post_view, name='post_create'),
    path('post/<int:pk>/delete/', views.delete_post_view, name='post_delete'),
    path('post/<int:pk>/like/', views.like_post_view, name='post_like'),

    # --- КОММЕНТАРИИ ---
    path('post/<int:pk>/comment/', views.add_comment_view, name='add_comment'),
    path('comment/<int:pk>/delete/', views.delete_comment_view, name='delete_comment'),

    # --- ПРОФИЛЬ И ПОДПИСКИ ---
    path('profile/edit/', views.edit_profile_view, name='edit_profile'),
    path('profile/<str:username>/', views.profile_view, name='profile'),
    path('follow/<str:username>/', views.follow_user_view, name='follow'),

    # --- УВЕДОМЛЕНИЯ ---
    path('notifications/', views.notifications_view, name='notifications'), # Новое: страница уведомлений

    # --- АВТОРИЗАЦИЯ ---
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]

# Подключение медиа-файлов (аватарки, обложки, фото постов)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)