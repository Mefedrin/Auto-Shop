from datetime import datetime
from django.urls import path
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from app import forms, views

urlpatterns = [
    # Главная страница открывается по корню сайта
    path('', views.home, name='home'),
    
    # Каталог товаров
    path('catalog/', views.catalog, name='catalog'),
    
    path('contact/', views.contact, name='contact'),
    path('about/', views.about, name='about'),
    
    path('cart/', views.cart_detail, name='cart'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/update/<int:product_id>/', views.update_cart, name='update_cart'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout, name='checkout'),
    path('order/success/<int:order_id>/', views.order_success, name='order_success'),
    path('profile/', views.profile_view, name='profile'),

    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    path('admin/', admin.site.urls),
]

# Раздача медиа-файлов (/media/conveyor.mp3 и др.)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)