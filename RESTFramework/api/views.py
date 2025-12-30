from django.shortcuts import render,get_object_or_404
from django.http import JsonResponse
from .models import Product,Order,OrderItem,User
from api.serializers import ProductSerializer,OrderSerializer,ProductInfoSerializer,OrderSummarySerializer,OrderCreateSerializer,UserSerializer
from rest_framework.response import Response
from rest_framework.decorators import api_view,action
from django.views.decorators.vary import vary_on_headers
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.db.models import Max
from rest_framework import generics
from rest_framework.decorators import api_view 
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated,IsAdminUser,AllowAny
from rest_framework.views import APIView
from api.filter import ProductFilter,InStockFilterBackend,OrderFilter
from rest_framework import filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.pagination import PageNumberPagination,LimitOffsetPagination
from rest_framework import viewsets
import django_filters
from rest_framework.throttling import ScopedRateThrottle
from api.tasks import send_order_confirmation_email
# Create your views here.


class UserListView(generics.ListAPIView) :
    queryset=User.objects.all()
    serializer_class=UserSerializer


# class ProductListAPIView(generics.ListAPIView):
#     queryset=Product.objects.all()
#     serializer_class=ProductSerializer

class ProductListCreateAPIView(generics.ListCreateAPIView):
    queryset=Product.objects.all()
    throttle_classes=[ScopedRateThrottle]
    serializer_class=ProductSerializer 
    #filterset_fields=('name','price')
    filterset_class=ProductFilter
    filter_backends=[DjangoFilterBackend,filters.SearchFilter,filters.OrderingFilter,InStockFilterBackend]

    search_fields=['=name','description']

    ordering_filter=['name','price','stock']

    pagination_class=LimitOffsetPagination#PageNumberPagination

     # pagination_class.page_size=2

    # pagination_class.page_query_param='pagenum'

    # pagination_class.page_size_query_param='size'

    # pagination_class.max_page_size=5

    @method_decorator(cache_page(60*15,key_prefix='product_list'))
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    def get_queryset(self):
        import time
        time.sleep(2)
        return super().get_queryset()

    def get_permissions(self):
        self.permission_classes=[AllowAny]
        if self.request.method == 'POST' :
            self.permission_classes=[IsAdminUser]
        return super().get_permissions()

class ProductDetailAPIView(generics.RetrieveUpdateDestroyAPIView) :
    queryset=Product.objects.all()
    serializer_class=ProductSerializer
    lookup_url_kwarg='product_id'
    def get_permissions(self):
        self.permission_classes=[AllowAny]
        if self.request.method  in ['PUT','PATCH','DELETE'] :
            self.permission_classes=[IsAdminUser]
        return super().get_permissions()

# class ProductCreateAPIView(generics.CreateAPIView) :
#     model=Product
#     serializer_class=ProductSerializer
#     def create(self, request, *args, **kwargs):
#         print(request.data)
#         return super().create(request, *args, **kwargs)


class OrderViewset(viewsets.ModelViewSet) :
    created_at=django_filters.DateFilter(field_name='created_at__date')
    queryset=Order.objects.prefetch_related('items__product')
    serializer_class=OrderSerializer
    permission_classes=[AllowAny]
    pagination_class=None
    filterset_class=OrderFilter
    permission_classes=[IsAuthenticated]

    filter_backends=[DjangoFilterBackend]
    
    @method_decorator(cache_page(60*15,key_prefix='order_list'))
    @method_decorator(vary_on_headers("Authorization"))
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


    def perform_create(self, serializer):
        order=serializer.save(user=self.request.user)
        send_order_confirmation_email.delay(order.order_id,self.request.user.email)

    def get_serializer_class(self):
        if self.action == "create" or self.action == 'update':
            return OrderCreateSerializer
        return super().get_serializer_class()

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff :
            qs=qs.filter(user=self.request.user)
        return qs

    # @action(detail=False,methods=['get'],url_path='user-orders')
    # def user_orders(self,request) :
    #     orders=self.get_queryset().filter(user=request.user)
    #     serializer=self.get_serializer(orders,many=True)
    #     return Response(serializer.data)


# class OrderListAPIView(generics.ListAPIView) :
#     queryset=Order.objects.prefetch_related('items','items__product').all()#orders=Order.objects.all()
#     serializer_class=OrderSerializer

# class UserOrderListAPIView(generics.ListAPIView) :
#     queryset=Order.objects.prefetch_related('items','items__product').all()
#     serializer_class=OrderSerializer
#     permission_classes=[IsAuthenticated]

#     def get_queryset(self):
#         qs=super().get_queryset()
#         return qs.filter(user=self.request.user)

class ProductInfoAPIView(APIView) :
    def get(self,request) :
        products=Product.objects.all()
        serializer=ProductInfoSerializer({
            'products':products,
            'count':len(products),
            'max_price':products.aggregate(max_price=Max('price'))['max_price']
        })
        return Response(serializer.data)

class UserOrderSummary(generics.ListAPIView) :
    serializer_class=OrderSummarySerializer
    permission_classes=[IsAuthenticated]
    def get_queryset(self):
        return (
            Order.objects
            .prefetch_related('items', 'items__product')
            .filter(user=self.request.user)
        )
#function based views

# @api_view(['GET'])
# def product_list(request) :
#     products=Product.objects.all()
#     serializer=ProductSerializer(products,many=True)
#     return Response(serializer.data)

# @api_view(['GET'])
# def product_detail(request,pk) :
#     product=get_object_or_404(Product,pk=pk)
#     serializer=ProductSerializer(product)
#     return Response(serializer.data)

# @api_view(['GET'])
# def order_detail(request) :
#     orders=Order.objects.prefetch_related('items','items__product').all()#orders=Order.objects.all()
#     serializer=OrderSerializer(orders,many=True)
#     return Response(serializer.data)

# @api_view(['GET'])
# def product_info(request) :
#     products=Product.objects.all()
#     serializer=ProductInfoSerializer({
#         'products':products,
#         'count':len(products),
#         'max_price':products.aggregate(max_price=Max('price'))['max_price']
#     })
#     return Response(serializer.data)