from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Post, Profile, Comment, Notification

# --- ЛЕНТА И ПОСТЫ ---

def post_list_view(request):
    # Общая лента (все посты)
    posts = Post.objects.all()
    return render(request, 'posts.html', {'posts': posts, 'tab': 'all'})

@login_required
def following_posts_view(request):
    # Лента только тех, на кого подписан юзер
    following_profiles = request.user.profile.following.all()
    following_users = [p.user for p in following_profiles]
    posts = Post.objects.filter(author__in=following_users)
    return render(request, 'posts.html', {'posts': posts, 'tab': 'following'})

@login_required
def create_post_view(request):
    if request.method == 'POST':
        content = request.POST.get('content')
        image = request.FILES.get('image')
        if content:
            post = Post.objects.create(author=request.user, content=content, image=image)
            # Уведомление подписчикам о новом посте
            followers = request.user.profile.followers.all()
            for follower_profile in followers:
                Notification.objects.create(
                    recipient=follower_profile.user,
                    sender=request.user,
                    notification_type='post',
                    post=post
                )
        return redirect('post_list')
    return render(request, 'post_form.html')

@login_required
def delete_post_view(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    return redirect('post_list')

@login_required
def like_post_view(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
        # Уведомление о лайке
        if post.author != request.user:
            Notification.objects.create(
                recipient=post.author, 
                sender=request.user, 
                notification_type='like', 
                post=post
            )
    return redirect(request.META.get('HTTP_REFERER', 'post_list'))

# --- ПРОФИЛЬ И ПОДПИСКИ ---

def profile_view(request, username):
    target_user = get_object_or_404(User, username=username)
    user_profile, created = Profile.objects.get_or_create(user=target_user)
    user_posts = Post.objects.filter(author=target_user)
    return render(request, 'profile.html', {'user_profile': user_profile, 'user_posts': user_posts})

@login_required
def edit_profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        profile.bio = request.POST.get('bio')
        if request.FILES.get('avatar'): profile.avatar = request.FILES.get('avatar')
        if request.FILES.get('cover'): profile.cover = request.FILES.get('cover')
        profile.save()
        return redirect('profile', username=request.user.username)
    return render(request, 'edit_profile.html', {'profile': profile})

@login_required
def follow_user_view(request, username):
    user_to_follow = get_object_or_404(User, username=username)
    if user_to_follow != request.user:
        my_profile = request.user.profile
        target_profile = user_to_follow.profile
        if my_profile.following.filter(id=target_profile.id).exists():
            my_profile.following.remove(target_profile)
        else:
            my_profile.following.add(target_profile)
            # Уведомление о подписке
            Notification.objects.create(recipient=user_to_follow, sender=request.user, notification_type='follow')
    return redirect('profile', username=username)

# --- КОММЕНТАРИИ ---

@login_required
def add_comment_view(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        text = request.POST.get('text')
        if text:
            Comment.objects.create(post=post, author=request.user, text=text)
            # Уведомление о комментарии
            if post.author != request.user:
                Notification.objects.create(
                    recipient=post.author, 
                    sender=request.user, 
                    notification_type='comment', 
                    post=post
                )
    return redirect(request.META.get('HTTP_REFERER', 'post_list'))

@login_required
def delete_comment_view(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if request.user == comment.author or request.user == comment.post.author:
        comment.delete()
    return redirect(request.META.get('HTTP_REFERER', 'post_list'))

# --- УВЕДОМЛЕНИЯ ---

@login_required
def notifications_view(request):
    notifications = request.user.notifications.all()
    # Помечаем как прочитанные при просмотре
    notifications.update(is_read=True)
    return render(request, 'notifications.html', {'notifications': notifications})

# --- РЕГИСТРАЦИЯ ---

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})