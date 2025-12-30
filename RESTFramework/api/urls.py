from django.contrib import admin
from django.urls import path,include
from . import views
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
urlpatterns = [
    path('products/',views.ProductListCreateAPIView.as_view()),
    #path('products/',views.product_list,name='product_list'),
    #path('products/create/',views.ProductCreateAPIView.as_view()),
    path('products/<int:product_id>',views.ProductDetailAPIView.as_view(),name='product-detail'),
    path('orders/summary',views.UserOrderSummary.as_view()),
    path('products/info/',views.ProductInfoAPIView.as_view(),name='product_info '),
    #path('orders/',views.OrderListAPIView.as_view()),
    #path('user-orders',views.UserOrderListAPIView.as_view(),name='user-orders'),
    path('user/',views.UserListView.as_view())
    

]
router=DefaultRouter()
router.register('orders',views.OrderViewset)
urlpatterns+=router.urls