from django.shortcuts import render,get_object_or_404
from drf_yasg.utils import swagger_auto_schema
from .serializers import *
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import *
from rest_framework.views import *
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import *
from .make_token import *
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework import viewsets, permissions
from .utils import generate_otp
# Create your views here.

class UserModelViewSet(ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializers

class LoginUser(APIView):
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(request_body=LoginSerializer, responses={200: TokenSerializer()})
    def post(self, request):
        """Foydalanuvchini login qilish va token olish"""
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        user = get_object_or_404(User, username=username)

        if not user.check_password(password):
            return Response({'detail': 'Noto\'g\'ri parol.'}, status=400)

        # Tokenlarni olish
        tokens = get_tokens_for_user(user)

        # Serializer orqali Response ga o'tkazish
        token_serializer = TokenSerializer(data=tokens)
        token_serializer.is_valid(raise_exception=True)

        return Response(token_serializer.data, status=200)

class SendOTP(APIView):
    @swagger_auto_schema(request_body=UserSerializers)
    def post(self, request):
        serializer = UserSerializers(data=request.data)
        serializer.is_valid(raise_exception=True)
        phone = request.data.get("phone")

        code = generate_otp()
        OTP.objects.create(
            phone=serializer.validated_data['phone'],
            code=code,
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password']
        )

        print("Kod",code)
        return Response({"message": "OTP sent successfully", "phone": phone})
    
class StaffRegister(APIView):
    @swagger_auto_schema(request_body=VerifyOTPSerializer)
    def post(self, request):
        code = request.data.get("otp")
        otp_obj = OTP.objects.filter(code=code).last()

        if not otp_obj or not otp_obj.is_valid():
            return Response({"error": "Invalid OTP"}, status=400)

        User.objects.create_user(
            username=otp_obj.username,
            password=otp_obj.password,
            phone=otp_obj.phone
        )

     
        otp_obj.delete()

        return Response({"message": "User created successfully"}, status=201)