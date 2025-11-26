from rest_framework import generics, viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .serializers import UserSerializer, ProductSerializer, CartSerializer, KYCSerializer, OrderSerializer
from .models import User, Product, Cart, KYC, Order, OrderItem

class IsAdminUser(permissions.BasePermission):
    """
    Custom permission to only allow admin users to access a view.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and getattr(request.user, 'role', '') == 'admin'

class IsVendorOrAdmin(permissions.BasePermission):
    """
    Custom permission to only allow vendor or admin users to access a view.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return getattr(request.user, 'role', '') in ['vendor', 'admin']

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.AllowAny]
        else:
            permission_classes = [permissions.IsAuthenticated, IsVendorOrAdmin]
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        if self.request.user.is_authenticated:
            if self.request.user.role == 'admin':
                return Product.objects.all()
            elif self.request.user.role == 'vendor':
                return Product.objects.filter(vendor=self.request.user)
        return Product.objects.all() # For unauthenticated or customer users, show all products (read-only)

    def perform_create(self, serializer):
        serializer.save(vendor=self.request.user)

class CartViewSet(viewsets.ModelViewSet):
    serializer_class = CartSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'], url_path='place-order')
    def place_order(self, request):
        user = request.user
        try:
            cart = Cart.objects.get(user=user)
        except Cart.DoesNotExist:
            return Response({'error': 'Cart not found.'}, status=status.HTTP_404_NOT_FOUND)

        cart_items = cart.items.all()
        if not cart_items:
            return Response({'error': 'Cart is empty.'}, status=status.HTTP_400_BAD_REQUEST)

        total_amount = 0
        order_items_data = []
        for item in cart_items:
            product = item.product
            if product.stock_qty < item.quantity:
                return Response({'error': f'Insufficient stock for {product.name}. Available: {product.stock_qty}, Requested: {item.quantity}'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Assuming base_price is the unit price for now
            unit_price = product.base_price if product.base_price is not None else 0
            total_amount += unit_price * item.quantity
            
            order_items_data.append({
                'product': product,
                'quantity': item.quantity,
                'unit_weight_g': product.weight_g,
                'unit_purity': product.purity,
                'unit_price': unit_price,
            })

        order = Order.objects.create(user=user, total_amount=total_amount)
        for item_data in order_items_data:
            OrderItem.objects.create(order=order, **item_data)
            # Reduce product stock
            item_data['product'].stock_qty -= item_data['quantity']
            item_data['product'].save()

        cart.items.all().delete() # Clear the cart
        cart.delete() # Delete the cart itself

        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class KYCViewSet(viewsets.GenericViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = KYCSerializer

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return KYC.objects.none() # Or raise an appropriate exception
        
        if self.request.user.role == 'admin':
            return KYC.objects.all()
        return KYC.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'], url_path='submit')
    def submit_kyc(self, request):
        """
        Allows a user to submit their KYC documents.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'status': 'KYC submitted successfully. Awaiting verification.'}, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'], permission_classes=[IsAdminUser], url_path='all')
    def list_all_kyc(self, request):
        """
        (Admin only) Lists all KYC submissions.
        """
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['patch'], permission_classes=[permissions.IsAuthenticated, IsAdminUser], url_path='verify')
    def verify_kyc(self, request, pk=None):
        """
        (Admin only) Verifies or rejects a KYC submission.
        """
        kyc = self.get_object()
        new_status = request.data.get('status')
        if new_status not in ['verified', 'rejected']:
            return Response({'error': 'Invalid status.'}, status=status.HTTP_400_BAD_REQUEST)
        
        kyc.status = new_status
        kyc.save()
        
        # Update user's kyc_status
        kyc.user.kyc_status = new_status
        kyc.user.save()
        
        return Response({'status': f'KYC status updated to {new_status}.'})


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role == 'admin':
            return Order.objects.all()
        return Order.objects.filter(user=self.request.user)

    @action(detail=True, methods=['patch'], permission_classes=[permissions.IsAuthenticated, IsAdminUser], url_path='update-status')
    def update_status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get('status')
        if new_status not in [choice[0] for choice in Order.STATUS_CHOICES]:
            return Response({'error': 'Invalid status.'}, status=status.HTTP_400_BAD_REQUEST)
        
        order.status = new_status
        order.save()
        serializer = self.get_serializer(order)
        return Response(serializer.data)