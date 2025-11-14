from decimal import Decimal
from .models import Product

class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get('cart')
        if not cart:
            cart = self.session['cart'] = {}
        self.cart = cart

    def add(self, product_id):
        product_id = str(product_id)
        product = Product.objects.get(id=product_id)  # product fetch করা
        if product_id in self.cart:
            self.cart[product_id]['quantity'] += 1
        else:
            self.cart[product_id] = {
                'quantity': 1,
                'price': str(product.discounted_price)  # discounted price save করা
            }
        self.save()

    def remove(self, product_id):
        product_id = str(product_id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def decrease(self, product_id):
        product_id = str(product_id)
        if product_id in self.cart:
            if self.cart[product_id]['quantity'] <= 1:
                self.remove(product_id)
            else:
                self.cart[product_id]['quantity'] -= 1
                self.save()

    def clear(self):
        self.session['cart'] = {}
        self.save()

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)

        for product in products:
            item = self.cart[str(product.id)]
            item['product'] = product
            item['total'] = Decimal(item['price']) * item['quantity']
            yield item

    def get_total_price(self):
        total = sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())
        return total

    def get_total_discount(self):
        discount = 0
        for product_id, item in self.cart.items():
            product = Product.objects.get(id=product_id)
            discount += (product.price - Decimal(item['price'])) * item['quantity']
        return discount

    def save(self):
        self.session.modified = True
