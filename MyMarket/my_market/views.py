from django.shortcuts import render, redirect, get_object_or_404
from .models import Category, Product, Cart, CartItem, Order, User
from .forms import ProductForm, OrderForm, RegistrationForm, UserEditForm
from django.http import HttpResponse
from django.contrib.auth import login, logout
from django.db.models import F, Q
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash


@login_required
def profile(request):
    if request.method == "POST":
        logout(request)
        return redirect('index')
    user = request.user
    context = {
        "username": user.username,
        "email": user.email,
        "phone": user.phone
    }
    return render(request, 'profile.html', context)


@login_required
def edit_profile(request):
    user = request.user
    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            update_session_auth_hash(request, user)
            return redirect('index')
    else:
        form = UserEditForm(instance=user)
    return render(request, 'edit_profile.html', {'form': form})


def registration(request):
    error_lst = []
    form = RegistrationForm()
    if request.method == "GET":
        return render(request, "reg.html", {"form": form, 'error_lst': error_lst})
    data = request.POST
    form = RegistrationForm(data)

    if not data.get('email').endswith("@gmail.com"):
        error_lst.append("Email повинен закінчуватись на @gmail.com")

    if not (data.get('phone').startswith("380") and
            len(data.get('phone')) == 12 and data.get('phone').isdigit()):
        error_lst.append("Телефон повинен починатися з 380 і мати 12 цифр")

    if not error_lst:
        user = form.save(commit=False)
        user.save()

        login(request, user)

        return redirect('index')
    return render(request, "reg.html", {"form": form, 'error_lst': error_lst})



def index(request):
    query = request.GET.get("q")
    products = Product.objects.all()
    categories = Category.objects.all()
    user = request.user
    name = user.username
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    return render(request, "index.html", {
        "products": products,
        "categories": categories,
        'name': name
    })


def category_products(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category)
    categories = Category.objects.all()
    return render(request, 'category.html', {
        'category': category,
        'products': products,
        'categories': categories
    })


def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    categories = Category.objects.all()
    return render(request, "show_product.html", {
        "product": product,
        "categories": categories
    })


def add_prod_to_cart(request):
    if request.method == "POST":
        prod_id = request.POST.get('prod_id')

        if not prod_id:
            return redirect('cart')
        try:
            prod = get_object_or_404(Product, id=prod_id)
        except Product.DoesNotExist:
            return redirect('cart')

        if request.user.is_authenticated:
            try:
                cart = Cart.objects.get(user_id=request.user)
            except Cart.DoesNotExist:
                cart = Cart.objects.create(user_id=request.user)
        else:
            cart_id = request.session.get('cart_id')
            if cart_id:
                try:
                    cart = Cart.objects.get(id=cart_id)
                except Cart.DoesNotExist:
                    cart = Cart.objects.create()
                    request.session["cart_id"] = cart.id
            else:
                cart = Cart.objects.create()
                request.session["cart_id"] = cart.id
        try:
            cartitem = CartItem.objects.get(product=prod, cart=cart)
            cartitem.amount += 1
            cartitem.save()
        except CartItem.DoesNotExist:
            CartItem.objects.create(product=prod, cart=cart, amount=1)
    return redirect('cart')


def merge_carts(permanent_cart, anonymous_cart):
    anon_items = anonymous_cart.cartitem_set.all()

    for anon_item in anon_items:
        try:
            perm_item = permanent_cart.cartitem_set.get(product=anon_item.product)
            perm_item.amount = F('amount') + anon_item.amount

            perm_item.save()
            anon_item.delete()

        except CartItem.DoesNotExist:
            anon_item.cart = permanent_cart
            anon_item.save()


def cart(request):
    amount = {}
    if request.user.is_authenticated:
        try:
            cart = Cart.objects.get(user_id=request.user)
        except Cart.DoesNotExist:
            cart = Cart.objects.create(user_id=request.user)

        ses_cart_id = request.session.get('cart_id')
        if ses_cart_id:
            try:
                an_cart = Cart.objects.get(id=ses_cart_id)
                merge_carts(permanent_cart=cart, anonymous_cart=an_cart)
                del request.session['cart_id']
                an_cart.delete()
            except Cart.DoesNotExist:
                pass
    else:
        cart_id = request.session.get('cart_id')
        if cart_id:
            try:
                cart = Cart.objects.get(id=cart_id)
            except Cart.DoesNotExist:
                cart = Cart.objects.create()
                request.session['cart_id'] = cart.id
        else:
            cart = Cart.objects.create()
            request.session['cart_id'] = cart.id

    prod = cart.product.all()
    cart_item = CartItem.objects.filter(cart=cart)
    for i in cart_item:
        amount[i.product.name] = i.amount
    total_amount = sum(i.amount for i in cart_item)
    total_price = sum(i.amount * i.product.price for i in cart_item)
    categories = Category.objects.all()
    return render(request, 'cart.html', {"carts": prod,
                                         'amount': amount,
                                         "total_amount": total_amount,
                                         'total_price': total_price,
                                         "categories": categories})


def del_from_cart(request):
    if request.method == "POST":

        prod_id = request.POST.get('prod_id')

        if not prod_id:
            return redirect('cart')
        try:
            prod = Product.objects.get(id=prod_id)
        except Product.DoesNotExist:
            return redirect('cart')

        if request.user.is_authenticated:
            try:
                cart = Cart.objects.get(user_id=request.user)
            except Cart.DoesNotExist:
                cart = Cart.objects.create(user_id=request.user)

        else:
            cart_id = request.session.get('cart_id')
            if cart_id:
                try:
                    cart = Cart.objects.get(id=cart_id)
                except Cart.DoesNotExist:
                    cart = Cart.objects.create()
                    request.session['cart_id'] = cart.id
            else:
                cart = Cart.objects.create()
                request.session['cart_id'] = cart.id

        cart_item = CartItem.objects.filter(cart=cart, product=prod)
        for i in cart_item:
            i.amount -= 1
            if i.amount <= 0:
                i.delete()
            else:
                i.save()

    return redirect('cart')


def add_to_cart(request):
    if request.method == "POST":

        prod_id = request.POST.get('prod_id')

        if not prod_id:
            return redirect('cart')
        try:
            prod = Product.objects.get(id=prod_id)
        except Product.DoesNotExist:
            return redirect('cart')

        if request.user.is_authenticated:
            try:
                cart = Cart.objects.get(user_id=request.user)
            except Cart.DoesNotExist:
                cart = Cart.objects.create(user_id=request.user)

        else:
            cart_id = request.session.get('cart_id')
            if cart_id:
                try:
                    cart = Cart.objects.get(id=cart_id)
                except Cart.DoesNotExist:
                    cart = Cart.objects.create()
                    request.session['cart_id'] = cart.id
            else:
                cart = Cart.objects.create()
                request.session['cart_id'] = cart.id

        cart_item = CartItem.objects.filter(cart=cart, product=prod)
        for i in cart_item:
            i.amount += 1
            i.save()

    return redirect('cart')


def make_order(request):
    error_list = []
    form = OrderForm()
    if request.method == "GET":
        error_list.clear()
        return render(request, 'order.html', {'form': form, "error_list": error_list})
    else:
        data = request.POST

        if not (str(data.get("number")).startswith("380") and len(str(data.get("number"))) == 12 and str(data.get("number")).isdigit()):
            error_list.append("Телефон повинен починатися з 380 і мати 12 цифр.")

        if not str(data.get('email')).endswith("@gmail.com"):
            error_list.append("Email повинен закінчуватись на @gmail.com")

        if not error_list:
            if request.user.is_authenticated:
                try:
                    cart = Cart.objects.get(user_id=request.user)
                    cart.delete()
                except Cart.DoesNotExist:
                    pass
            else:
                cart_id = request.session.get('cart_id')
                if cart_id:
                    try:
                        cart = Cart.objects.get(id=cart_id)
                        cart.delete()
                        del request.session['cart_id']
                    except Cart.DoesNotExist:
                        pass
            order = Order(name=data.get('name'),
                          surname=data.get('surname'),
                          number=data.get('number'),
                          email=data.get('email'),
                          adress=data.get('adress'))
            order.save()
            return redirect('index')
        return render(request, 'order.html', {'form': form, "error_list": error_list})
