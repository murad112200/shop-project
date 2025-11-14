# shop/models.py
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from decimal import Decimal


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True, null=True)  # ফিল্ডটা আছে?
    discount_percentage = models.PositiveIntegerField(default=0)
    

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True)
    image = models.ImageField(upload_to='products/')
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percentage = models.PositiveIntegerField(default=0)
    
    

    def __str__(self):
        return self.name 

    @property
    def discounted_price(self):
        from .models import Offer  

        if self.discount_percentage > 0:
            discount = Decimal(self.discount_percentage) / Decimal(100)
            return self.price - (self.price * discount)


        offer = Offer.objects.filter(
            category=self.category, active=True
        ).order_by('-discount').first() 
        if offer:
            discount = Decimal(offer.discount) / Decimal(100)
            return self.price - (self.price * discount)


        if self.category and self.category.discount_percentage > 0:
            discount = Decimal(self.category.discount_percentage) / Decimal(100)
            return self.price - (self.price * discount)

        return self.price

    @property
    def discount_saved(self):
        return self.price - self.discounted_price



class Order(models.Model):
    STATUS_CHOICES = [
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='processing')
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id} - {self.status}"
    

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)  

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"
    

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    instance.profile.save()


class Offer(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    discount = models.IntegerField()
    active = models.BooleanField(default=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True)  # নতুন ফিল্ড

    def __str__(self):
        return self.title   
    


@receiver(post_save, sender=Offer)
def send_offer_email(sender, instance, created, **kwargs):
    if created and instance.active:
        from django.contrib.auth.models import User
        users = User.objects.filter(email__isnull=False).exclude(email='')
        
        subject = f"🎉 New Offer: {instance.title}"
        message = f"{instance.description}\n\nEnjoy {instance.discount}% OFF on {instance.category.name} category!"
        from_email = 'muradislam01757@gmail.com'  
        recipient_list = [user.email for user in users]

        if recipient_list:
            send_mail(subject, message, from_email, recipient_list, fail_silently=False)

class CartModel(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"

    @property
    def item_total(self):
        return self.product.discounted_price * self.quantity

    @property
    def discount_amount(self):
        return (self.product.price - self.product.discounted_price) * self.quantity



