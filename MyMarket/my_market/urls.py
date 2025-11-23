from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.conf import settings
from django.conf.urls.static import static
from .views import *
from django.urls import path

urlpatterns = [
    path('', index, name='index'),
    path('category/<int:category_id>/', category_products, name='category_products'),
    path('product/<int:product_id>/', product_detail, name='product_detail'),
    path('cart/', cart, name='cart'),
    path('del_from_cart/', del_from_cart, name='del_f_c'),
    path('add_to_cart/', add_to_cart, name='add_t_c'),
    path('make_order/', make_order, name='make_order'),
    path('add_prod_to_cart/', add_prod_to_cart, name='add_prod'),
    path('reg/', registration, name='reg'),
    path('profile/', profile, name='profile'),
    path('edit_profile/', edit_profile, name='edit_profile'),
] + static(settings.STATIC_URL)


