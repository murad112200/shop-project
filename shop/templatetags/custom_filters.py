from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Returns the value for the given key from dictionary"""
    return dictionary.get(key)

@register.filter
def discount_price(price, discount):
    """Calculates discounted price"""
    return price - (price * discount / 100)

@register.filter
def mul(value, arg):
    """Multiplies two numbers"""
    return value * arg

@register.filter
def cart_total(cart_items, product_offers):
    total = 0
    for item in cart_items:
        offer = product_offers.get(item.product.id)
        price = item.product.price
        if offer:
            price = price - (price * offer.discount / 100)
        total += price * item.quantity
    return total


@register.filter
def total_saved(cart_items, product_offers):
    """মোট কত টাকা সেভ হয়েছে"""
    saved = 0
    for item in cart_items:
        offer = product_offers.get(item.product.id)
        if offer:
            original = item.product.price * item.quantity
            discounted = (item.product.price - (item.product.price * offer.discount / 100)) * item.quantity
            saved += (original - discounted)
    return saved
