from django.contrib import admin
from user.models import * 

# Register your models here.

@admin.register(User)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'email', 'password',]

@admin.register(OTPManager)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'email', 'otp',]
