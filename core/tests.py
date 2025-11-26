from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import KYC, Product, Cart, CartItem, Order, OrderItem
from PIL import Image
from io import BytesIO

User = get_user_model()

class AuthTestCase(APITestCase):
    def setUp(self):
        self.register_url = reverse('auth_register')
        self.token_obtain_pair_url = reverse('token_obtain_pair')

    def test_user_registration(self):
        """
        Ensure we can register a new user.
        """
        data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpassword123',
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(User.objects.get().username, 'testuser')
        self.assertEqual(User.objects.get().role, 'customer') # Check default role

    def test_user_login(self):
        """
        Ensure a registered user can log in and get a token.
        """
        # First, create a user
        user = User.objects.create_user(username='loginuser', email='login@example.com', password='loginpassword123')

        # Then, attempt to log in
        data = {
            'email': 'login@example.com',
            'password': 'loginpassword123'
        }
        response = self.client.post(self.token_obtain_pair_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue('access' in response.data)
        self.assertTrue('refresh' in response.data)

class KYCTestCase(APITestCase):
    def setUp(self):
        self.customer_user = User.objects.create_user(username='customer', email='customer@example.com', password='password123', role='customer')
        self.admin_user = User.objects.create_user(username='admin', email='admin@example.com', password='password123', role='admin')
        
        # Create a dummy image for upload
        image_buffer = BytesIO()
        Image.new('RGB', (1, 1), color = 'red').save(image_buffer, format='PNG')
        image_buffer.seek(0)
        self.dummy_image = SimpleUploadedFile("test_image.png", image_buffer.getvalue(), content_type="image/png")

        self.kyc_submit_url = reverse('kyc-submit-kyc')
        self.kyc_list_all_url = reverse('kyc-list-all-kyc')
        self.token_obtain_pair_url = reverse('token_obtain_pair')

        # Obtain admin token
        response = self.client.post(self.token_obtain_pair_url, {'email': 'admin@example.com', 'password': 'password123'}, format='json')
        self.admin_token = response.data['access']

    def test_kyc_submission(self):
        """
        Ensure a customer can submit their KYC.
        """
        self.client.force_authenticate(user=self.customer_user)
        data = {
            'document_type': 'national_id',
            'document_front_image': self.dummy_image
        }
        response = self.client.post(self.kyc_submit_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(KYC.objects.count(), 1)
        self.customer_user.refresh_from_db()
        self.assertEqual(self.customer_user.kyc_status, 'pending')

    def test_kyc_submission_twice(self):
        """
        Ensure a user cannot submit KYC twice.
        """
        self.client.force_authenticate(user=self.customer_user)
        # First submission
        KYC.objects.create(user=self.customer_user, document_type='passport', document_front_image=self.dummy_image)
        
        # Second submission attempt
        data = {
            'document_type': 'national_id',
            'document_front_image': self.dummy_image
        }
        response = self.client.post(self.kyc_submit_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_all_kyc_as_admin(self):
        """
        Ensure an admin can list all KYC submissions.
        """
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(self.kyc_list_all_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_list_all_kyc_as_customer(self):
        """
        Ensure a customer cannot list all KYC submissions.
        """
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.get(self.kyc_list_all_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_verify_kyc_as_admin(self):
        """
        Ensure an admin can verify a KYC submission.
        """
        kyc_submission = KYC.objects.create(user=self.customer_user, document_type='passport', document_front_image=self.dummy_image)
        
        url = reverse('kyc-verify-kyc', kwargs={'pk': kyc_submission.pk})
        
        # Verify
        response = self.client.patch(url, {'status': 'verified'}, format='json', HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.customer_user.refresh_from_db()
        self.assertEqual(self.customer_user.kyc_status, 'verified')

        # Reject
        response = self.client.patch(url, {'status': 'rejected'}, format='json', HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.customer_user.refresh_from_db()
        self.assertEqual(self.customer_user.kyc_status, 'rejected')

    def test_verify_kyc_as_customer(self):
        """
        Ensure a customer cannot verify a KYC submission.
        """
        kyc_submission = KYC.objects.create(user=self.customer_user, document_type='passport', document_front_image=self.dummy_image)
        self.client.force_authenticate(user=self.customer_user)
        
        url = reverse('kyc-verify-kyc', kwargs={'pk': kyc_submission.pk})
        response = self.client.patch(url, {'status': 'verified'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class ProductVendorTestCase(APITestCase):
    def setUp(self):
        self.customer_user = User.objects.create_user(username='customer', email='customer2@example.com', password='password123', role='customer')
        self.vendor_user = User.objects.create_user(username='vendor', email='vendor@example.com', password='password123', role='vendor')
        self.admin_user = User.objects.create_user(username='admin', email='admin2@example.com', password='password123', role='admin')

        self.product_list_url = reverse('product-list')
        self.token_obtain_pair_url = reverse('token_obtain_pair')

        # Obtain tokens
        response = self.client.post(self.token_obtain_pair_url, {'email': 'vendor@example.com', 'password': 'password123'}, format='json')
        self.vendor_token = response.data['access']

        response = self.client.post(self.token_obtain_pair_url, {'email': 'admin2@example.com', 'password': 'password123'}, format='json')
        self.admin_token = response.data['access']

        response = self.client.post(self.token_obtain_pair_url, {'email': 'customer2@example.com', 'password': 'password123'}, format='json')
        self.customer_token = response.data['access']

        # Create some products
        self.product1_data = {
            'sku': 'PROD001', 'name': 'Gold Bar 1oz', 'description': 'Pure gold bar',
            'purity': 24, 'weight_g': 31.1, 'base_price': 1800.00, 'stock_qty': 10
        }
        self.product2_data = {
            'sku': 'PROD002', 'name': 'Gold Coin 0.5oz', 'description': 'Pure gold coin',
            'purity': 22, 'weight_g': 15.55, 'base_price': 900.00, 'stock_qty': 20
        }
        self.product3_data = {
            'sku': 'PROD003', 'name': 'Silver Bar 10oz', 'description': 'Pure silver bar',
            'purity': 999, 'weight_g': 311.0, 'base_price': 250.00, 'stock_qty': 5
        }

        # Vendor creates product1
        self.client.post(self.product_list_url, self.product1_data, format='json', HTTP_AUTHORIZATION=f'Bearer {self.vendor_token}')
        self.product1 = Product.objects.get(sku='PROD001')

        # Admin creates product2
        self.client.post(self.product_list_url, self.product2_data, format='json', HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        self.product2 = Product.objects.get(sku='PROD002')

    def test_customer_can_list_products(self):
        """
        Ensure a customer can list all products.
        """
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.get(self.product_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2) # product1 and product2

    def test_unauthenticated_can_list_products(self):
        """
        Ensure an unauthenticated user can list all products.
        """
        response = self.client.get(self.product_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_customer_cannot_create_product(self):
        """
        Ensure a customer cannot create a product.
        """
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.post(self.product_list_url, self.product3_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_vendor_can_create_product(self):
        """
        Ensure a vendor can create a product and it's associated with them.
        """
        self.client.force_authenticate(user=self.vendor_user)
        response = self.client.post(self.product_list_url, self.product3_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        product = Product.objects.get(sku='PROD003')
        self.assertEqual(product.vendor, self.vendor_user)

    def test_vendor_can_list_only_their_products(self):
        """
        Ensure a vendor can only list their own products.
        """
        self.client.force_authenticate(user=self.vendor_user)
        response = self.client.get(self.product_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['sku'], self.product1.sku)

    def test_admin_can_list_all_products(self):
        """
        Ensure an admin can list all products.
        """
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(self.product_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_vendor_can_update_their_product(self):
        """
        Ensure a vendor can update their own product.
        """
        self.client.force_authenticate(user=self.vendor_user)
        url = reverse('product-detail', kwargs={'pk': self.product1.pk})
        updated_data = {'name': 'Updated Gold Bar 1oz'}
        response = self.client.patch(url, updated_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product1.refresh_from_db()
        self.assertEqual(self.product1.name, 'Updated Gold Bar 1oz')

    def test_vendor_cannot_update_other_vendor_product(self):
        """
        Ensure a vendor cannot update another vendor's product.
        """
        self.client.force_authenticate(user=self.vendor_user)
        url = reverse('product-detail', kwargs={'pk': self.product2.pk}) # product2 created by admin
        updated_data = {'name': 'Attempted Update'}
        response = self.client.patch(url, updated_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND) # Should be 404 because they can't see it

    def test_admin_can_update_any_product(self):
        """
        Ensure an admin can update any product.
        """
        self.client.force_authenticate(user=self.admin_user)
        url = reverse('product-detail', kwargs={'pk': self.product1.pk}) # product1 created by vendor
        updated_data = {'name': 'Admin Updated Gold Bar 1oz'}
        response = self.client.patch(url, updated_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product1.refresh_from_db()
        self.assertEqual(self.product1.name, 'Admin Updated Gold Bar 1oz')


class OrderManagementTestCase(APITestCase):
    def setUp(self):
        self.customer_user = User.objects.create_user(username='customer_order', email='customer_order@example.com', password='password123', role='customer')
        Cart.objects.create(user=self.customer_user) # Explicitly create cart
        self.admin_user = User.objects.create_user(username='admin_order', email='admin_order@example.com', password='password123', role='admin')
        self.vendor_user = User.objects.create_user(username='vendor_order', email='vendor_order@example.com', password='password123', role='vendor')

        self.product_list_url = reverse('product-list')
        self.cart_detail_url = reverse('cart-detail', kwargs={'pk': self.customer_user.cart.pk})
        self.place_order_url = reverse('cart-place-order')
        self.order_list_url = reverse('order-list')
        self.token_obtain_pair_url = reverse('token_obtain_pair')

        # Obtain tokens
        response = self.client.post(self.token_obtain_pair_url, {'email': 'customer_order@example.com', 'password': 'password123'}, format='json')
        self.customer_token = response.data['access']

        response = self.client.post(self.token_obtain_pair_url, {'email': 'admin_order@example.com', 'password': 'password123'}, format='json')
        self.admin_token = response.data['access']

        # Create products
        self.product1 = Product.objects.create(
            vendor=self.vendor_user, sku='ORDERPROD001', name='Order Gold Bar', description='Test gold bar',
            purity=24, weight_g=31.1, base_price=100.00, stock_qty=5
        )
        self.product2 = Product.objects.create(
            vendor=self.vendor_user, sku='ORDERPROD002', name='Order Silver Coin', description='Test silver coin',
            purity=999, weight_g=10.0, base_price=10.00, stock_qty=10
        )

    def test_place_order_from_empty_cart(self):
        """
        Ensure a user cannot place an order from an empty cart.
        """
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.post(self.place_order_url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Cart is empty.')

    def test_place_order_insufficient_stock(self):
        """
        Ensure a user cannot place an order if product stock is insufficient.
        """
        self.client.force_authenticate(user=self.customer_user)
        cart = self.customer_user.cart
        CartItem.objects.create(cart=cart, product=self.product1, quantity=10) # Stock is 5
        
        response = self.client.post(self.place_order_url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Insufficient stock', response.data['error'])

    def test_place_order_success(self):
        """
        Ensure a user can successfully place an order.
        """
        self.client.force_authenticate(user=self.customer_user)
        cart = self.customer_user.cart
        CartItem.objects.create(cart=cart, product=self.product1, quantity=2)
        CartItem.objects.create(cart=cart, product=self.product2, quantity=1)

        response = self.client.post(self.place_order_url)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(OrderItem.objects.count(), 2)
        self.assertEqual(Cart.objects.filter(user=self.customer_user).count(), 0) # Cart should be deleted

        self.product1.refresh_from_db()
        self.assertEqual(self.product1.stock_qty, 3) # 5 - 2 = 3
        self.product2.refresh_from_db()
        self.assertEqual(self.product2.stock_qty, 9) # 10 - 1 = 9

    def test_customer_can_list_their_orders(self):
        """
        Ensure a customer can list only their own orders.
        """
        self.client.force_authenticate(user=self.customer_user)
        # Place an order first
        cart = self.customer_user.cart
        CartItem.objects.create(cart=cart, product=self.product1, quantity=1)
        self.client.post(self.place_order_url)

        response = self.client.get(self.order_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['user'], self.customer_user.id)

    def test_admin_can_list_all_orders(self):
        """
        Ensure an admin can list all orders.
        """
        # Customer places an order
        self.client.force_authenticate(user=self.customer_user)
        cart = self.customer_user.cart
        CartItem.objects.create(cart=cart, product=self.product1, quantity=1)
        self.client.post(self.place_order_url)

        # Admin lists orders
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(self.order_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['user'], self.customer_user.id)

    def test_admin_can_update_order_status(self):
        """
        Ensure an admin can update the status of any order.
        """
        # Customer places an order
        self.client.force_authenticate(user=self.customer_user)
        cart = self.customer_user.cart
        CartItem.objects.create(cart=cart, product=self.product1, quantity=1)
        self.client.post(self.place_order_url)
        order = Order.objects.first()

        # Admin updates order status
        self.client.force_authenticate(user=self.admin_user)
        url = reverse('order-update-status', kwargs={'pk': order.pk})
        response = self.client.patch(url, {'status': 'paid'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        order.refresh_from_db()
        self.assertEqual(order.status, 'paid')

    def test_customer_cannot_update_order_status(self):
        """
        Ensure a customer cannot update the status of an order.
        """
        # Customer places an order
        self.client.force_authenticate(user=self.customer_user)
        cart = self.customer_user.cart
        CartItem.objects.create(cart=cart, product=self.product1, quantity=1)
        self.client.post(self.place_order_url)
        order = Order.objects.first()

        # Customer tries to update order status
        url = reverse('order-update-status', kwargs={'pk': order.pk})
        response = self.client.patch(url, {'status': 'shipped'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)