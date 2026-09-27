from django.contrib import admin
from .models import CarVehicle, Part, Order

@admin.register(CarVehicle)
class CarVehicleAdmin(admin.ModelAdmin):
    list_display = ('vin', 'brand', 'model_name', 'year')
    search_fields = ('vin', 'brand', 'model_name')

@admin.register(Part)
class PartAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'car_brand', 'brand', 'price', 'quantity')
    search_fields = ('title', 'car_brand', 'brand')
    list_filter = ('car_brand', 'brand')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'phone', 'total_price', 'created_at')
    search_fields = ('customer_name', 'phone')