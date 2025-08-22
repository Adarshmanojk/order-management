from rest_framework import serializers
from .models import User, Product, Order, OrderItem

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'role')
        read_only_fields = ('role',)

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ('id', 'name', 'description', 'price', 'stock')

class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = OrderItem
        fields = ('id', 'product', 'product_name', 'quantity', 'price')
        read_only_fields = ('price', 'product_name') # Price is set by backend, product_name is for display


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Order
        fields = ('id', 'user', 'created_at', 'updated_at', 'total_amount', 'items')
        read_only_fields = ('user', 'created_at', 'updated_at')

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        order = Order.objects.create(**validated_data)
        total_amount = 0
        for item_data in items_data:
            product = item_data['product']
            # Ensure the price stored is the current price of the product
            order_item = OrderItem.objects.create(order=order, price=product.price, **item_data)
            total_amount += order_item.get_total_price()
        order.total_amount = total_amount
        order.save()
        return order

    def to_representation(self, instance):
        # Override to ensure total_amount is calculated on retrieval
        instance.total_amount = instance.calculate_total_amount()
        instance.save() # Save the calculated total for persistence
        return super().to_representation(instance)
