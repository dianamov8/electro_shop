from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db.models import Model, IntegerField, CharField, PositiveIntegerField, DateTimeField, ForeignKey, TextField, DecimalField, ImageField, CASCADE, ManyToManyField, EmailField


class User(AbstractUser):
    phone = IntegerField(null=True, blank=True)
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name=('groups'),
        blank=True,
        related_name="my_market_user_set",
        related_query_name="my_market_user",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name=('user permissions'),
        blank=True,
        related_name="my_market_user_permissions",
        related_query_name="my_market_user",
    )


class Category(Model):
    name = CharField(max_length=100, unique=True, verbose_name="Назва категорії")

    def __str__(self):
        return self.name


class Product(Model):
    category = ForeignKey(Category, on_delete=CASCADE, related_name="products", verbose_name="Категорія")
    name = CharField(max_length=200, verbose_name="Назва товару")
    description = TextField(verbose_name="Опис")
    price = DecimalField(max_digits=10, decimal_places=2, verbose_name="Ціна")
    image = ImageField(upload_to="products/", blank=True, null=True, verbose_name="Зображення")
    stock = PositiveIntegerField(default=0, verbose_name="Кількість на складі")
    created_at = DateTimeField(auto_now_add=True, verbose_name="Дата додавання")


class Cart(Model):
    product = ManyToManyField(Product, through='CartItem')
    user_id = ForeignKey(User, on_delete=CASCADE, null=True)


class CartItem(Model):
    product = ForeignKey(Product, on_delete=CASCADE)
    cart = ForeignKey(Cart, on_delete=CASCADE)
    amount = IntegerField(default=1)


    def __int__(self):
        return self.amount


class Order(Model):
    name = CharField(max_length=50)
    surname = CharField(max_length=50)
    number = IntegerField()
    email = EmailField()
    adress = CharField(max_length=150)





