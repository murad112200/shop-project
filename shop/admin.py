from django.contrib import admin
from shop.models import Product, Category, Order, Profile, Offer, CartModel

admin.site.register(Product)
admin.site.register(Category)
admin.site.register(Order)
admin.site.register(Profile)
admin.site.register(Offer)
admin.site.register(CartModel)
