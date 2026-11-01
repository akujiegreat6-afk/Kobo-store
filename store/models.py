from django.db import models
from django.conf import settings

class Product(models.Model):
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=50)
    price = models.PositiveIntegerField()
    description = models.TextField(blank=True)
    stock = models.PositiveIntegerField(default=10)
    image = models.ImageField(upload_to="products/", blank=True)

    @property
    def in_stock(self):
         return self.stock > 0

    def __str__(self):
        return self.name
# Create your models here.
class Order(models.Model):
    STATUS_CHOICES = [
            ("pending", "Pending payment"),
            ("paid", "Paid"),
            ("processing", "Processing"),
            ("shipped", "Shipped"),
            ("delivered", "Delivered"),
            ("cancelled", "Cancelled"),
        ]
    customer_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30)
    address = models.TextField()
    email = models.EmailField(blank=True)
    reference = models.CharField(max_length=100, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    total = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id} - {self.customer_name}"

class OrderItem(models.Model):
        order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
        product = models.ForeignKey(Product, on_delete=models.PROTECT)
        quantity = models.PositiveIntegerField()
        price = models.PositiveIntegerField()

        def __str__(self):
            return f"{self.quantity} x {self.product.name}"
