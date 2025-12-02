from .models import *
from rest_framework import serializers
from rest_framework.serializers import ModelSerializer
from attr import *
from django.contrib.auth import authenticate



class UserSerializers(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username' , 'email' , 'password' , 'phone']
        read_only_fields = ['is_admin' , 'is_staff' , 'is_active']

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only = True)


    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        try:
            user = User.objects.get(username = username)
        except User.DoesNotExist:
            raise serializers.ValidationError(
                {
                    'success' : False,
                    'delail': "User does not exist"
                }
            )
        
        auth_user = authenticate(username = user.username , password = password)
        if auth_user is None:
            raise serializers.ValidationError(
                {
                    'success' : False,
                    'detail': "Username or password is invalid"
                }
            )
        
        attrs['user'] = auth_user
        return attrs
    

class TokenSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField() 
   

class VerifyOTPSerializer(serializers.Serializer):
    otp = serializers.CharField(max_length=6)