from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import User, Product, Order, OrderItem
from .serializers import UserSerializer, ProductSerializer, OrderSerializer, OrderItemSerializer
from .permissions import IsAdminUser, IsCustomerUser


# User Authentication and Registration Views
class UserRegistrationView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (permissions.AllowAny,)

    def perform_create(self, serializer):
        # By default, new users are customers
        user = serializer.save(role='customer')
        


# Product Views (Admin Only for CUD)
class ProductListCreateAPIView(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            self.permission_classes = [IsAdminUser]
        else:
            self.permission_classes = [permissions.AllowAny] # Anyone can list products
        return [permission() for permission in self.permission_classes]


class ProductRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = (IsAdminUser,)

# Order Views
class OrderListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = OrderSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.is_admin():
            return Order.objects.all()
        elif user.is_authenticated and user.is_customer():
            return Order.objects.filter(user=user)
        return Order.objects.none() # No orders for unauthenticated users

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_permissions(self):
        if self.request.method == 'POST':
            self.permission_classes = [permissions.IsAuthenticated, IsCustomerUser]
        else:
            self.permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in self.permission_classes]


class OrderRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = OrderSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.is_admin():
            return Order.objects.all()
        elif user.is_authenticated and user.is_customer():
            return Order.objects.filter(user=user)
        return Order.objects.none()

    def get_permissions(self):
        # Admin can update/delete any order, customer can only view their own
        if self.request.method in permissions.SAFE_METHODS: # GET, HEAD, OPTIONS
            self.permission_classes = [permissions.IsAuthenticated]
        else: # PUT, PATCH, DELETE
            self.permission_classes = [IsAdminUser]
        return [permission() for permission in self.permission_classes]
