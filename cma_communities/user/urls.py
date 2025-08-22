from django.urls import path
from user.apis import *



urlpatterns = [

    path('user/login/', Login.as_view()), 
    path('user/get_tokens/', GetTokens.as_view()), 
    path('user/change_password/', ChangePassword.as_view()), 
    path('user/send_otp/', SendOtp.as_view()), 
    
]