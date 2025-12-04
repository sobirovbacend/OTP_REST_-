from rest_framework import serializers
from .models import *

class TodoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Todo
        fields = '__all__'


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        # fields = '__all__'
        fields = ['first_name','last_name','phone','username','password']

        def create(self, validated_data):
            user = User(**validated_data)
            user.set_password(validated_data['password'])
            user.save()
            return user

class PhoneRegisterSerializer(serializers.Serializer):
    phone = serializers.CharField()

    def validate_phone(self,value):
        if User.objects.filter(phone=value).exists():
            raise serializers.ValidationError("Xato phone nomer bor!! ")
        return value


class PhoneConfirmSerializer(serializers.Serializer):
    phone = serializers.CharField()
    code = serializers.IntegerField()


class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['first_name','last_name','phone','username','password']

    def create(self,validated_data):
        user = User(**validated_data)
        user.set_password(validated_data['password'])
        user.save()
        return user