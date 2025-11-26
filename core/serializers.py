from rest_framework import serializers
from .models import User, Product, Cart, CartItem, Order, OrderItem, KYC

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'role', 'kyc_status')
        extra_kwargs = {
            'password': {'write_only': True},
            'kyc_status': {'read_only': True},
            'role': {'read_only': True}
        }

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            # Role is not set at registration, defaults to 'customer'
        )
        return user

class KYCSerializer(serializers.ModelSerializer):
    class Meta:
        model = KYC
        fields = ('document_type', 'document_front_image', 'document_back_image')

    def create(self, validated_data):
        user = self.context['request'].user
        # Check if KYC already exists
        if KYC.objects.filter(user=user).exists():
            raise serializers.ValidationError("KYC details already submitted.")
        
        kyc = KYC.objects.create(user=user, **validated_data)
        
        # Update user's kyc_status
        user.kyc_status = 'pending'
        user.save()
        
        return kyc

class ProductSerializer(serializers.ModelSerializer):
    vendor = serializers.PrimaryKeyRelatedField(read_only=True)
    base_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)

    class Meta:
        model = Product
        fields = '__all__'

class CartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = ('id', 'product', 'quantity')

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = ('id', 'user', 'items', 'created_at', 'updated_at')

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ('id', 'product', 'quantity', 'unit_price')

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ('id', 'user', 'items', 'total_amount', 'status', 'created_at', 'updated_at')
