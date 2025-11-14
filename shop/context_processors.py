from .models import Category,Offer



def cart_item_count(request):
    cart = request.session.get('cart', {})
    count = sum(cart.values())
    return {'cart_item_count': count}



def categories_processor(request):
    categories = Category.objects.all()
    return {'all_categories': categories}
# context_processors.py


def all_categories(request):
    categories = Category.objects.all()  # সমস্ত ক্যাটাগরি নিয়ে আসা
    return {'all_categories': categories}



def active_offers(request):
    offers = Offer.objects.filter(active=True)
    return {'active_offers': offers}
