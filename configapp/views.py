import random
from django.core.cache import cache
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from .serializers import *
from datetime import timedelta
from django.utils import timezone

class UserViewSet(ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
#


class TodoViewSet(ModelViewSet):
    queryset = Todo.objects.all()
    serializer_class = TodoSerializer
    permission_classes = [IsAuthenticated]


    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Todo.objects.none()
        return Todo.objects.filter(user=self.request.user)

    @action(detail=False, methods=['GET'])
    def oneweekresult(self,request):
        one_week_ago = timezone.now() - timedelta(days=7)
        todos = Todo.objects.filter(user=request.user,created_at__gte=one_week_ago)
        serializer = self.get_serializer(todos, many=True)
        return Response(serializer.data)


    @action(detail=False, methods=['GET'])
    def done_tasks(self,request):
        todos = Todo.objects.filter(user=request.user,is_done =True)
        serializer = self.get_serializer(todos, many=True)
        return Response(serializer.data)


    @action(detail=False, methods=['GET'])
    def not_done_tasks(self,request):
        todos = Todo.objects.filter(user=request.user,is_done =False)
        serializer = self.get_serializer(todos, many=True)
        return Response(serializer.data)


class PhoneRegister(APIView):
    @swagger_auto_schema(request_body=PhoneRegisterSerializer)
    def post(self,request):
        serializer = PhoneRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone = serializer.validated_data['phone']
        code = random.randint(100000,999999)
        cache.set(f"otp_{phone}", code, timeout=180)
        print(f"Shu nomerning [{phone}] tasdiqlash kodi:{code}")

        return Response({"status": True, 'code':'code terminalda!: '}, status.HTTP_200_OK)



class PhoneConfirm(APIView):
    @swagger_auto_schema(request_body=PhoneConfirmSerializer)
    def post(self,request):
        serializer = PhoneConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone = serializer.validated_data['phone']
        code = serializer.validated_data['code']
        real_code = cache.get(f"otp_{phone}")

        if str(code) == str(real_code):
            cache.set(f'confirm:{phone}', True,timeout=180)
            return Response({"status": True, 'massage': 'phone confirmed! tasdiqlandi register qilish mumkun'})
        else:
            return Response({"status": False, 'massage':' code hato!!!'},status= status.HTTP_400_BAD_REQUEST)


class UserRegister(APIView):
    @swagger_auto_schema(request_body=RegisterSerializer)
    def post(self,request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            phone = serializer.validated_data['phone']
            result = cache.get(f"confirm:{phone}")
            if result:
                serializer.save(is_user=True)
                return Response({'status':True,'massage': "Registerdan otildi"},status.HTTP_200_OK)
            else:
                return Response({'status':False,'massage': "Registerdan otilmadi afsus"},status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({'status':False,'massage':serializer.errors},status=status.HTTP_400_BAD_REQUEST)