from django.urls import path
from . import views
urlpatterns = [
    path('',views.listings,name='marketplace'),
    path('restaurant/<int:pk>/',views.restaurant,name='restaurant'),
    path('cart/',views.cart,name='cart'),
    path('cart/add/<int:pk>/',views.add_to_cart,name='add_to_cart'),
    path('cart/update/<int:pk>/',views.update_cart,name='update_cart'),
    path('checkout/',views.checkout,name='checkout'),
    path('orders/',views.customer_orders,name='customer_orders'),
    path('orders/<int:pk>/',views.order_detail,name='order_detail'),
    path('vendor-orders/',views.vendor_orders,name='vendor_orders'),
    path('vendor-orders/<int:pk>/status/',views.update_order,name='update_order'),
]
