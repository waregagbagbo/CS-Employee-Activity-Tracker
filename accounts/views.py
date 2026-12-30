from rest_framework.authtoken.models import Token
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.status import HTTP_201_CREATED
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from Employee_Tracker.serializers import EmployeeProfileSerializer
from .models import Employee
from .serializers import UserRegistrationSerializer, UserLoginSerializer
from rest_framework import generics, status, viewsets
from django.contrib.auth import login, logout, get_user_model
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes
from django.contrib.auth.hashers import check_password



# our standalone custom user model object instead of direct import
User = get_user_model()

# we can use API VIEW to enable user registration
class UserRegistration(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # object instance
        user = serializer.save()
        user.set_password(serializer.validated_data['password'])
        user.save()
        message = {'message':'User created successfully'}
        return Response(message,status=status.HTTP_201_CREATED,headers={})


class UserLogin(APIView):
    serializer_class = UserLoginSerializer
    permission_classes = [AllowAny]
    authentication_classes = [TokenAuthentication]

    @staticmethod
    def post(request):
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        user.save()
        login(request, user)
        # get the token from the signals
        token,created = Token.objects.get_or_create(user=user)
        #token = {'token':user.auth_token.key}, # send the str part token

        # get employee ID
        employee_id = None
        user_type = 'employee_agent'

        try:
            employee = Employee.objects.get(user=user)
            employee_id = employee.id

        except Employee.DoesNotExist:
            pass


        context = {"message":'User logged in successfully',
                   'token':token.key,
                   'username':user.username,
                   'id':employee_id,
                   'user_type':user.user_type
                   }
        return Response(context,status=status.HTTP_200_OK)

# logout view for token authentication
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [SessionAuthentication, TokenAuthentication]

    def post(self,request):
        # checks if user has auth token to be deleted
        if hasattr(request.user, 'auth_token'):
            request.user.auth_token.delete()

        logout(request) # for session auth clearing
        context ={'message':'User logged out successfully'}
        return Response(context, status=status.HTTP_200_OK)
        #return Response(context,status=HTTP_201_CREATED,headers={})

    # the traditional django using unsecure GET
    #def get(self, request):
       # return self.post(request)

# password change view
@api_view(['POST'])
@permission_classes(IsAuthenticated)
def password_change(request):
    #fetch the object
    user = request.user

    # Get the JSON data by using data instead of POST
    current_password = request.data.get('current_password')
    new_password = request.data.get('new_password')

    # confirm the input parameters
    if not current_password or not new_password:
        return Response({'error': 'Both current and new password are required'},
                        status=status.HTTP_400_BAD_REQUEST
        )
    # validate correctness of current pass
    if not check_password(current_password, user.password):
        return Response(
            {'error': 'Current password is incorrect'},status=status.HTTP_400_BAD_REQUEST
        )

    # validate strength of new password
    if len(new_password) < 8:
        return Response({'error': 'New password must be at least 8 characters'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Update password
    user.set_password(new_password)
    user.save()

    return Response({'message':'Password changed successfully'}, status=HTTP_201_CREATED)


# swagger view
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = EmployeeProfileSerializer

    @extend_schema(
        summary="List all users",
        description="Retrieve a list of all users in the system",
        tags=['Users']
    )
    def list(self, request):
        return super().list(request)

    @extend_schema(
        summary="Create a new user",
        description="Create a new user with the provided information",
        tags=['Users'],
        examples=[
            OpenApiExample(
                'Create User Example',
                value={
                    'username': 'john_doe',
                    'email': 'john@example.com',
                    'first_name': 'John',
                    'last_name': 'Doe'
                }
            )
        ]
    )
    def create(self, request):
        return super().create(request)






