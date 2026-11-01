from django.contrib import admin
from .models import Product, Order, OrderItem
# Register your models here.
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "stock")
    list_editable = ("stock",)

class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "status", "total", "created_at")
    list_editable = ("status",)
    list_filter = ("status",)
admin.site.register(Product, ProductAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem)