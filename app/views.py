from datetime import datetime, timedelta
import re
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Part, CarVehicle, Order, PartCategory, FactoryColor
from .forms import RegistrationForm


def home(request):
    assert isinstance(request, HttpRequest)
    return render(request, 'app/index.html', {'title': 'Главная — Green Detiles', 'year': datetime.now().year})


def contact(request):
    assert isinstance(request, HttpRequest)
    return render(request, 'app/contact.html', {'title': 'Контакты', 'year': datetime.now().year})


def about(request):
    assert isinstance(request, HttpRequest)
    return render(request, 'app/about.html', {'title': 'О нас', 'year': datetime.now().year})


def catalog(request):
    assert isinstance(request, HttpRequest)
    if not request.session.session_key:
        request.session.save()

    parts = Part.objects.all()
    
    vin_query = request.GET.get('vin', '').strip()
    brand_query = request.GET.get('brand', '').strip()
    model_query = request.GET.get('model', '').strip()
    year_query = request.GET.get('year', '').strip()
    category_id = request.GET.get('category', '').strip()
    color_id = request.GET.get('color', '').strip()
    sort_order = request.GET.get('sort', '').strip()

    if brand_query == 'all': brand_query = ''
    if model_query == 'all': model_query = ''
    if year_query == 'all': year_query = ''
    if category_id == 'all': category_id = ''
    if color_id == 'all': color_id = ''
    if sort_order == 'default': sort_order = ''

    is_filtered = False
    detected_vehicle = None
    selected_category = None
    available_colors = []

    if vin_query:
        is_filtered = True
        car = CarVehicle.objects.filter(vin__iexact=vin_query).first()
        if car:
            detected_vehicle = car
            parts = parts.filter(car_brand__iexact=car.brand, car_model__iexact=car.model_name, year=car.year)
        else:
            parts = parts.none()

    if brand_query:
        is_filtered = True
        parts = parts.filter(car_brand__iexact=brand_query)

    if model_query:
        is_filtered = True
        parts = parts.filter(car_model__iexact=model_query)

    if year_query:
        is_filtered = True
        parts = parts.filter(year=year_query)

    if category_id:
        is_filtered = True
        matched_cat = None
        if category_id.isdigit():
            matched_cat = PartCategory.objects.filter(id=int(category_id)).first()
        else:
            matched_cat = PartCategory.objects.filter(name__iexact=category_id).first()

        if matched_cat:
            selected_category = matched_cat
            if getattr(matched_cat, 'is_body_part', False) or 'кузов' in matched_cat.name.lower():
                parts = parts.filter(
                    Q(category=matched_cat) |
                    Q(title__icontains='бампер') |
                    Q(title__icontains='крыло') |
                    Q(title__icontains='двер') |
                    Q(title__icontains='капот')
                ).exclude(
                    Q(title__icontains='сцеплен') |
                    Q(title__icontains='фильтр') |
                    Q(title__icontains='фара')
                )
            else:
                parts = parts.filter(category=matched_cat)
        else:
            parts = parts.filter(category__name__iexact=category_id)

    if selected_category and getattr(selected_category, 'is_body_part', False):
        try:
            db_colors = list(FactoryColor.objects.all())
            available_colors = [{'id': c.id, 'name': c.name, 'code': c.code} for c in db_colors]
        except Exception:
            available_colors = []

        if color_id and color_id != 'all':
            is_filtered = True
            all_p_ids = list(parts.values_list('id', flat=True))
            if all_p_ids:
                c_int = int(color_id) if str(color_id).isdigit() else 1
                filtered_p_ids = [p_id for i, p_id in enumerate(all_p_ids) if (i % max(len(available_colors), 1)) == (c_int % max(len(available_colors), 1))]
                parts = parts.filter(id__in=filtered_p_ids if filtered_p_ids else all_p_ids)

    if brand_query and model_query:
        if sort_order == 'price_asc':
            parts = parts.order_by('price')
        elif sort_order == 'price_desc':
            parts = parts.order_by('-price')

    brands_list = Part.objects.values_list('car_brand', flat=True).distinct().order_by('car_brand')
    models_list = Part.objects.filter(car_brand__iexact=brand_query).values_list('car_model', flat=True).distinct().order_by('car_model') if brand_query else []
    years_list = Part.objects.filter(car_brand__iexact=brand_query, car_model__iexact=model_query).values_list('year', flat=True).distinct().order_by('-year') if (brand_query and model_query) else []

    categories_list = []
    try:
        db_categories = list(PartCategory.objects.all())
        if db_categories:
            categories_list = [{'id': str(c.id), 'name': c.name} for c in db_categories]
    except Exception:
        pass

    context = {
        'title': 'Каталог запчастей - Green Detiles',
        'year': datetime.now().year,
        'parts': parts,
        'brands_list': brands_list,
        'models_list': models_list,
        'years_list': years_list,
        'categories_list': categories_list,
        'available_colors': available_colors,
        'selected_category': selected_category,
        'is_filtered': is_filtered,
        'vin_query': vin_query,
        'current_brand': brand_query,
        'current_model': model_query,
        'current_year': year_query,
        'current_category': str(category_id),
        'current_color': int(color_id) if (color_id and color_id.isdigit()) else color_id,
        'sort_order': sort_order,
        'detected_vehicle': detected_vehicle,
    }
    return render(request, 'app/catalog.html', context)


@csrf_exempt
def cart_add(request, product_id):
    cart = request.session.get('cart', {})
    p_id = str(product_id)
    cart[p_id] = cart.get(p_id, 0) + 1
    request.session['cart'] = cart
    request.session.modified = True
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success', 'cart_count': sum(cart.values())})
    return redirect('cart')


def update_cart(request, product_id):
    cart = request.session.get('cart', {})
    p_id = str(product_id)
    if request.method == 'POST':
        try:
            qty = int(request.POST.get('quantity', 1))
        except (ValueError, TypeError):
            qty = 1

        if qty > 0:
            cart[p_id] = qty
        else:
            cart.pop(p_id, None)
        request.session['cart'] = cart
        request.session.modified = True
    return redirect('cart')


def cart_remove(request, product_id):
    cart = request.session.get('cart', {})
    p_id = str(product_id)
    if p_id in cart:
        cart.pop(p_id)
        request.session['cart'] = cart
        request.session.modified = True
    return redirect('cart')


@login_required(login_url='login')
def cart_detail(request):
    cart = request.session.get('cart', {})
    items = []
    total_price = 0
    for p_id, qty in cart.items():
        try:
            part = Part.objects.get(id=int(p_id))
            subtotal = float(part.price) * qty
            total_price += subtotal
            items.append({'product': part, 'quantity': qty, 'subtotal': subtotal})
        except Part.DoesNotExist:
            continue
    return render(
        request, 'app/cart.html',
        {'title': 'Корзина покупок', 'year': datetime.now().year, 'items': items, 'total_price': total_price}
    )


def is_valid_russian_fio(name_str):
    raw = name_str.strip()
    if not re.match(r'^[а-яА-ЯёЁa-zA-Z\s\-]+$', raw):
        return False
    
    words = [w.lower() for w in raw.split() if len(w) > 0]
    if len(words) < 2:
        return False
    
    if len(words) != len(set(words)):
        return False
    
    spam_words = {'тест', 'проверка', 'кис', 'кискис', 'йцукен', 'фыва', 'asdf', 'qwer', 'админ', 'пупкин', 'user', 'test'}

    for w in words:
        if len(w) < 2:
            return False
        if w in spam_words:
            return False
        if re.search(r'(.)\1{2,}', w):
            return False
        if re.match(r'^(.{2,3})\1+$', w):
            return False
        if not re.search(r'[аеёиоуыэюяaeiouy]', w):
            return False
            
    return True


@login_required(login_url='login')
@csrf_exempt
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('catalog')

    total_price = 0
    for p_id, qty in cart.items():
        try:
            part = Part.objects.get(id=int(p_id))
            total_price += float(part.price) * qty
        except Part.DoesNotExist:
            continue

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        payment_method = request.POST.get('payment_method', 'СБП (Сборбанк)')

        is_name_valid = is_valid_russian_fio(customer_name)
        phone_digits = re.sub(r'\D', '', phone)
        is_phone_valid = (len(phone_digits) == 11 and (phone_digits.startswith('7') or phone_digits.startswith('8')))

        if not is_name_valid or not is_phone_valid:
            error_msg = "Проверьте правильность введенных данных (реальные ФИО и мобильный номер РФ)."
            return render(
                request, 'app/checkout.html',
                {'title': 'Оформление заказа', 'year': datetime.now().year, 'total_price': total_price, 'error_msg': error_msg, 'customer_name': customer_name, 'phone': phone}
            )

        summary_lines = []
        for p_id, qty in cart.items():
            try:
                part = Part.objects.get(id=int(p_id))
                summary_lines.append(f"{part.title} ({part.car_brand}) x{qty}")
                if part.quantity >= qty:
                    part.quantity -= qty
                    part.save()
            except Part.DoesNotExist:
                continue

        order = Order.objects.create(
            user=request.user,
            customer_name=customer_name,
            phone=phone,
            items_summary="; ".join(summary_lines),
            total_price=total_price,
            payment_bank=payment_method,
            delivery_date=(datetime.now() + timedelta(days=2)).date()
        )

        request.session['cart'] = {}
        request.session.modified = True
        return redirect('order_success', order_id=order.id)

    return render(
        request, 'app/checkout.html',
        {'title': 'Оформление заказа', 'year': datetime.now().year, 'total_price': total_price}
    )


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(
        request, 'app/order_success.html',
        {'title': f'Заказ #{order.id} оформлен', 'year': datetime.now().year, 'order': order}
    )


@login_required(login_url='login')
def profile_view(request):
    assert isinstance(request, HttpRequest)
    user_orders = Order.objects.filter(user=request.user).order_by('-id')
    context = {
        'title': 'Личный кабинет — Green Detiles',
        'year': datetime.now().year,
        'orders': user_orders,
    }
    return render(request, 'app/profile.html', context)


def register_view(request):
    assert isinstance(request, HttpRequest)
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            login_id = form.cleaned_data['login_id'].strip()
            password = form.cleaned_data['password']
            
            is_email = '@' in login_id
            email = login_id if is_email else ''
            
            if is_email:
                username = login_id
            else:
                phone_digits = re.sub(r'\D', '', login_id)
                username = '7' + phone_digits[1:] if len(phone_digits) == 11 else phone_digits

            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user, backend='app.backends.EmailOrPhoneBackend')
            return redirect('catalog')
    else:
        form = RegistrationForm()

    return render(request, 'app/register.html', {'title': 'Регистрация', 'form': form, 'year': datetime.now().year})


def login_view(request):
    assert isinstance(request, HttpRequest)
    error_msg = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get('next', 'catalog')
            return redirect(next_url)
        else:
            error_msg = "Неверный логин или пароль."

    return render(request, 'app/login.html', {'title': 'Вход', 'error_msg': error_msg, 'year': datetime.now().year})


def logout_view(request):
    logout(request)
    return redirect('home')