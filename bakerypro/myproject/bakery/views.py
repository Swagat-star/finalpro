from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegistrationForm, LoginForm, ProductForm, OrderForm
from .models import Product, Order


def home(request):
    """Home page"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


def register(request):
    """User registration page"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = RegistrationForm()
    
    return render(request, 'bakery/register.html', {'form': form})


def login_view(request):
    """User login page"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name or username}!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'bakery/login.html', {'form': form})


def logout_view(request):
    """User logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required(login_url='login')
def dashboard(request):
    """Dashboard page after successful login"""
    products_count = Product.objects.filter(created_by=request.user).count()
    orders_count = Order.objects.filter(created_by=request.user).count()
    
    context = {
        'user': request.user,
        'products_count': products_count,
        'orders_count': orders_count,
    }
    return render(request, 'bakery/dashboard.html', context)


@login_required(login_url='login')
def products_list(request):
    """View all products"""
    products = Product.objects.filter(created_by=request.user)
    context = {
        'products': products,
        'total_products': products.count(),
    }
    return render(request, 'bakery/products_list.html', context)


@login_required(login_url='login')
def product_detail(request, pk):
    """View product details"""
    product = get_object_or_404(Product, pk=pk, created_by=request.user)
    return render(request, 'bakery/product_detail.html', {'product': product})


@login_required(login_url='login')
def orders_list(request):
    """View all orders"""
    orders = Order.objects.filter(created_by=request.user)
    context = {
        'orders': orders,
        'total_orders': orders.count(),
    }
    return render(request, 'bakery/orders_list.html', context)


@login_required(login_url='login')
def order_detail(request, pk):
    """View order details"""
    order = get_object_or_404(Order, pk=pk, created_by=request.user)
    return render(request, 'bakery/order_detail.html', {'order': order})


@login_required(login_url='login')
def add_product(request):
    """Add new product"""
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.created_by = request.user
            product.save()
            messages.success(request, 'Product added successfully!')
            return redirect('products_list')
    else:
        form = ProductForm()
    
    return render(request, 'bakery/add_product.html', {'form': form})


@login_required(login_url='login')
def edit_product(request, pk):
    """Edit product"""
    product = get_object_or_404(Product, pk=pk, created_by=request.user)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('product_detail', pk=product.id)
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'bakery/edit_product.html', {'form': form, 'product': product})


@login_required(login_url='login')
def delete_product(request, pk):
    """Delete product"""
    product = get_object_or_404(Product, pk=pk, created_by=request.user)
    
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted successfully!')
        return redirect('products_list')
    
    return render(request, 'bakery/delete_product.html', {'product': product})


@login_required(login_url='login')
def add_order(request):
    """Add new order"""
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.created_by = request.user
            # Auto-generate order number if not provided
            if not order.order_number:
                from datetime import datetime
                order.order_number = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            order.save()
            messages.success(request, 'Order created successfully!')
            return redirect('orders_list')
    else:
        form = OrderForm()
        # Filter products to only show user's products
        form.fields['product'].queryset = Product.objects.filter(created_by=request.user)
    
    return render(request, 'bakery/add_order.html', {'form': form})


@login_required(login_url='login')
def edit_order(request, pk):
    """Edit order"""
    order = get_object_or_404(Order, pk=pk, created_by=request.user)
    
    if request.method == 'POST':
        form = OrderForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, 'Order updated successfully!')
            return redirect('order_detail', pk=order.id)
    else:
        form = OrderForm(instance=order)
        form.fields['product'].queryset = Product.objects.filter(created_by=request.user)
    
    return render(request, 'bakery/edit_order.html', {'form': form, 'order': order})


@login_required(login_url='login')
def delete_order(request, pk):
    """Delete order"""
    order = get_object_or_404(Order, pk=pk, created_by=request.user)
    
    if request.method == 'POST':
        order.delete()
        messages.success(request, 'Order deleted successfully!')
        return redirect('orders_list')
    
    return render(request, 'bakery/delete_order.html', {'order': order})

