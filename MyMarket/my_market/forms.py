from django.forms import ModelForm, TextInput, EmailInput, ValidationError
from .models import Product, Order, User
# from django.contrib.auth.models import User


class UserEditForm(ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'phone', 'password']
        widgets = {
            'username': TextInput(attrs={'class': 'form-control'}),
            'email': EmailInput(attrs={'class': 'form-control'}),
            "password": TextInput(attrs={'class': "form-control"}),
            'phone': TextInput(attrs={'class': 'form-control'}),
        }


class ProductForm(ModelForm):
    class Meta:
        model = Product
        fields = ['category', "name", 'description', 'price', 'image']


class OrderForm(ModelForm):
    class Meta:
        model = Order
        fields = ['name', 'surname', 'number', 'email', 'adress']

        widgets = {
            "name": TextInput(attrs={"placeholder": "Введіть ім'я"}),
            "surname": TextInput(attrs={"placeholder": "Введіть прізвище"}),
            "number": TextInput(attrs={"placeholder": "380..."}),
            "email": EmailInput(attrs={"placeholder": "example@gmail.com"}),
            "adress": TextInput(attrs={"placeholder": "Введіть адресу доставки"})
        }



class RegistrationForm(ModelForm):
    class Meta:
        model = User
        fields = ['username', 'phone', 'email', 'password']

        widgets = {
            "username": TextInput(attrs={"placeholder": "Введіть ім'я"}),
            "phone": TextInput(attrs={"placeholder": "380..."}),
            "email": EmailInput(attrs={"placeholder": "example@gmail.com"}),
            "password": TextInput(attrs={'placeholder': "Введіть пароль"})
        }
        help_texts = {
            'username': ''
        }