from django.conf import settings
from rest_framework import generics
import json
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
import re
from datetime import date
import random
from user.models import *
from helper.functions import *
from helper import messages
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from accounts.models import Employee






class Login(generics.CreateAPIView):
    """ 
    API TO LOGIN USER
    """
    # serializer_class = LoginSerializer
    
    def create(self, request, *args, **kwargs):
        email = request.data.get('email')
        password = request.data.get('password')

        user = User.objects.filter(email=email)
        if not user.exists() :
            return Response(ResponseHandling.failure_response_message(messages.USER_NOT_EXIST, ""), status=status400)
        user = authenticate(email=email, password=password)
        if user is not None :
            token = get_tokens_for_user(user)

            employee_obj = Employee.objects.filter(user=user).first()
            if employee_obj :
                user_type = employee_obj.job_title
            else :
                user_type = ""    

            is_password_change_required = user.is_password_change_required

            token['user_type'] = user_type 
            token['is_password_change_required'] = is_password_change_required
            return Response(ResponseHandling.success_response_message(messages.LOGIN_SUCCESS, token), status=status200)
        return Response(ResponseHandling.failure_response_message(messages.INVALID_PASSWORD, ""), status=status400)



class GetTokens(APIView):
    """
    Api to get user tokens

    """
    def post(self, request, *args, **kwargs): 
        email = request.data.get('email', None)

        user_obj = User.objects.filter(email=email).first()
        if user_obj :
            token = get_tokens_for_user(user_obj)
            return Response(ResponseHandling.success_response_message(messages.LOGIN_SUCCESS, {"token" : token, "user_type" : user_obj.user_type}), status=status200)
        
        user_obj = User.objects.create(email=email)

        employee_obj = Employee.objects.filter(email=email).first()
        if not employee_obj :
            user_obj.delete()
            return Response(ResponseHandling.failure_response_message(messages.ACCESS_DENIED, ""), status=status400)
        
        employee_obj.user = user_obj
        employee_obj.save()

        user_obj.user_type = employee_obj.job_title
        user_obj.save()

        token = get_tokens_for_user(user_obj)
        return Response(ResponseHandling.success_response_message(messages.LOGIN_SUCCESS, {"token" : token, "user_type" : user_obj.user_type}), status=status200)



class ChangePassword(APIView):
    """
    Api to change password

    """
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs): 
        new_password = request.data.get('password')

        user_email = request.user.email

        user_obj = User.objects.filter(email=user_email).first()
        
        user_obj.set_password(new_password)
        user_obj.is_password_change_required = False
        user_obj.save()
        
        return Response(ResponseHandling.success_response_message(messages.PASSWORD_CHANGED_SUCCESS, ""), status=status200)



class SendOtp(APIView):
    """
    Api to send otp to verify email to change password (if user forget password)

    """
   
    def post(self, request, *args, **kwargs):
        user_email = request.data.get('email')
        
        if not User.objects.filter(email=user_email).exists() :
            return Response(ResponseHandling.failure_response_message(messages.USER_NOT_EXIST, ""), status=status400)
        
        otp = generate_otp()
        send_otp(user_email,otp)

        instance = OTPManager.objects.filter(email=user_email)
        if instance.exists():
                instance.delete()
                
        OTPManager.objects.create(email=user_email, otp=otp)
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)
        
