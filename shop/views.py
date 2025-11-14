from email.message import EmailMessage
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from .models import Category, Order, OrderItem
from .models import Product, CartModel
from .forms import UserAuthentacitonForm, LoginForm, ProfileForm

# ========== Base & Home ==========
def base(request):
    categories = Category.objects.all()
    order = None
    if request.user.is_authenticated:
        order = Order.objects.filter(user=request.user, status='processing').last()
    return render(request, 'base.html', {'categories': categories, 'order': order})


def product_list(request):
    products = Product.objects.all()
    return render(request, 'shop/product_list.html', {'products': products})


def product_detail(request, pk):
    # Product get
    product = get_object_or_404(Product, pk=pk)

    # Related products (same category, exclude current)
    related_products = Product.objects.filter(
        category=product.category
    ).exclude(pk=pk)[:4]

    # Active offers for this product
    offers = Offer.objects.filter(category=product.category, active=True)
    
    # Prepare dictionary for template
    product_offers = {}
    for offer in offers:
        # Apply offer to all products in category
        category_products = offer.category.product_set.all()
        for p in category_products:
            product_offers[p.id] = offer

    return render(request, "shop/product_detail.html", {
        "product": product,
        "related_products": related_products,
        "product_offers": product_offers
    })

def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category)

    return render(request, "shop/category_detail.html", {
        "category": category,
        "products": products
    })

def category_products(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    products = category.product_set.all()
    offers = Offer.objects.filter(category=category, active=True)  # ঐ ক্যাটাগরির active offers

    product_offers = {}
    for product in products:
        offer = offers.filter(category=product.category).first()
        if offer:
            product_offers[product.id] = offer

    return render(request, 'shop/home.html', {
        'products': products,
        'product_offers': product_offers,
        'offers': offers,  # ✅ এখানে pass করতে হবে
    })

# ========== Cart (Database Based) ==========
def cart_view(request):
    cart_items = CartModel.objects.filter(user=request.user)
    
    total_price = sum(item.item_total for item in cart_items)
    total_discount = sum(item.discount_amount for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total_price': total_price,
        'total_discount': total_discount,
    }
    return render(request, 'cart.html', context)

    
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = CartModel.objects.get_or_create(user=request.user, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('cart_view')

def decrease_quantity(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item = get_object_or_404(CartModel, user=request.user, product=product)
    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()
    return redirect('cart_view')

def remove_from_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item = get_object_or_404(CartModel, user=request.user, product=product)
    cart_item.delete()
    return redirect('cart_view')
# ========== Buy Now ==========
@login_required
def buy_now(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = CartModel.objects.get_or_create(user=request.user, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('cart_view')


@login_required(login_url='login')
def add_to_cart_after_login(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = CartModel(request)  # ✅ Using session-based cart
    cart.add(product.id)  # ✅ Send product.id not product
    return redirect('cart_view')


# ========== Order ==========
@login_required
def confirm_order(request):
    cart_items = CartModel.objects.filter(user=request.user)
    total_price = sum(item.product.price * item.quantity for item in cart_items)

    if not cart_items:
        messages.warning(request, "Your cart is empty.")
        return redirect('product_list')

    order = Order.objects.create(
        user=request.user,
        status='processing',
        total_price=total_price
    )

    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )

    cart_items.delete()  # Clear DB cart
    return render(request, 'order_confirmed.html', {
        'cart_items': cart_items,
        'total_price': total_price,
        'order': order
    })


# ========== Authentication ==========
def signup(req):
    form = UserAuthentacitonForm()
    if req.method == "POST":
        form = UserAuthentacitonForm(req.POST)
        if form.is_valid():
            user = form.save(commit=False)
            password = form.cleaned_data.get('password')
            user.set_password(password)
            user.username = form.cleaned_data.get('username')
            user.save()
            return redirect('login')
    return render(req, 'signup.html', {"data": form})


def login_view(req):
    form = LoginForm()
    if req.method == "POST":
        form = LoginForm(req.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            user = authenticate(req, username=username, password=password)
            if user is not None:
                login(req, user)
                return redirect('home')
            else:
                form.add_error(None, "Invalid email or password")
    return render(req, 'login.html', {"data2": form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_orders.html', {'orders': orders})


@login_required
def profile_view(request):
    return render(request, 'profile.html')



def profile_photo_upload(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if form.is_valid():
            form.save()
            # redirect or message
    else:
        form = ProfileForm(instance=request.user.profile)
    return render(request, 'profile_photo_upload.html', {'form': form})


@login_required
def profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)

    context = {
        'user': request.user,
        'form': form,
    }
    return render(request, 'profile.html', context)

def product_list(request):
    query = request.GET.get('q')  # ইউজারের সার্চ ইনপুট
    if query:
        products = Product.objects.filter(name__icontains=query)  # নাম মিললে দেখাবে
    else:
        products = Product.objects.all()  # নাহলে সব দেখাবে

    context = {
        'products': products,
        'query': query,  # template-এ current search দেখানোর জন্য
    }
    return render(request, 'product/product_list.html', context)

def about_views(req):
    return render(req, "about.html")


def contact_views(req):
    return render(req, "contact.html")



from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.conf import settings
from .models import Offer

def signup(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        user = User.objects.create_user(username=username, email=email, password=password)
        user.is_active = False
        user.save()

        # Send activation email
        current_site = get_current_site(request)
        subject = 'Activate your account'
        message = render_to_string('activation_email.html', {
            'user': user,
            'domain': current_site.domain,
            'uid': urlsafe_base64_encode(force_bytes(user.pk)),
            'token': default_token_generator.make_token(user),
        })
        send_mail(subject, message, settings.EMAIL_HOST_USER, [user.email])

        return render(request, 'signup_success.html')
    return render(request, 'signup.html')

def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except:
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        return render(request, 'activation_success.html')
    else:
        return render(request, 'activation_failed.html')



def send_offer_emails(request):
    offers = Offer.objects.filter(active=True)
    if not offers.exists():
        return render(request, 'shop/offer_result.html', {'message': 'No active offers to send.'})

    subject = "Exciting Offers from Our Website!"
    message_body = "\n\n".join([f"{offer.title}\n{offer.description}" for offer in offers])

    sent_count = 0
    for user in User.objects.filter(is_active=True):
        if user.email:
            send_mail(
                subject,
                f"Hello {user.username},\n\nCheck out our latest offers:\n\n{message_body}",
                settings.EMAIL_HOST_USER,
                [user.email],
                fail_silently=False,
            )
            sent_count += 1

    return render(request, 'shop/offer_result.html', {'message': f"Emails sent to {sent_count} users."})


def home(request):
    products = Product.objects.all()
    offers = Offer.objects.filter(active=True)  # navbar-এর নিচে marquee-এর জন্য

    product_offers = {}
    for product in products:
        offer = offers.filter(category=product.category).first()
        if offer:
            product_offers[product.id] = offer

    return render(request, 'shop/home.html', {
        'products': products,
        'product_offers': product_offers,
        'offers': offers,  # ✅ এখানে pass করতে হবে
    })




