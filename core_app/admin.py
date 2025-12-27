from django.contrib import admin
from .models import Post, Profile
from .models import Notification

admin.site.register(Post)
admin.site.register(Profile)
admin.site.register(Notification)