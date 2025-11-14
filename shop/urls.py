from django.urls import path
from . import views

urlpatterns = [
    path('', views.product_list, name='product_list'),  
    path('profile/', views.profile_view, name='profile'),
    path('category/<int:category_id>/', views.category_products, name='category_products'),  
    path("product/<int:pk>/", views.product_detail, name="product_detail"),
    path("category/<slug:slug>/", views.category_detail, name="category_detail"),

    # Cart
    path('cart/', views.cart_view, name='cart_view'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/decrease/<int:product_id>/', views.decrease_quantity, name='decrease_quantity'),
    
    # Buy Now and Confirm
    path('buy-now/<int:product_id>/', views.buy_now, name='buy_now'),
    path('confirm_order/', views.confirm_order, name='confirm_order'),

    # Auth
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # After login cart
    path('add-to-cart-after-login/<int:product_id>/', views.add_to_cart_after_login, name='add_to_cart_after_login'),

    path('orders/', views.my_orders, name='my_orders'),
    path('about/', views.about_views, name='about'),
    path('contact/', views.contact_views, name='contact'),
    path('activate/<uidb64>/<token>/', views.activate, name='activate'),

    path('', views.home, name='product_list'),
    path('send-offer-emails/', views.send_offer_emails, name='send_offer_emails'),
]
