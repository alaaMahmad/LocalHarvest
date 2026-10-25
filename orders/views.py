from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db import transaction
from django.db.models import F

from farms.models import Produce
from .models import Order, OrderItem
from .forms import OrderCheckoutForm


class CheckoutError(Exception):
    pass


@login_required
@require_POST
def add_to_cart(request, produce_id):
    """Add a valid quantity of produce to the session cart."""

    produce = get_object_or_404(
        Produce,
        id=produce_id,
        is_active=True
    )

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        messages.error(request, "الرجاء إدخال كمية صحيحة.")
        return redirect('farms:produce_detail', produce_id=produce.id)

    if quantity <= 0:
        messages.error(request, "يجب أن تكون الكمية أكبر من صفر.")
        return redirect('farms:produce_detail', produce_id=produce.id)

    cart = request.session.get('cart', {})

    if not isinstance(cart, dict):
        cart = {}

    # Remove invalid entries and normalize quantities.
    cleaned_cart = {}

    for item_id, item_quantity in cart.items():
        try:
            item_id = int(item_id)
            item_quantity = int(item_quantity)
        except (TypeError, ValueError):
            continue

        if item_quantity <= 0:
            continue

        if Produce.objects.filter(
            id=item_id,
            is_active=True
        ).exists():
            cleaned_cart[str(item_id)] = item_quantity

    cart = cleaned_cart

    # Do not allow products from different farms in one order.
    existing_ids = [int(item_id) for item_id in cart.keys()]
    existing_farm_ids = set(
        Produce.objects.filter(id__in=existing_ids)
        .values_list('farm_id', flat=True)
    )

    if existing_farm_ids and existing_farm_ids != {produce.farm_id}:
        messages.error(
            request,
            "السلة تحتوي منتجات من مزرعة أخرى. "
            "أكمل طلبك الحالي أولاً قبل إضافة منتجات من مزرعة مختلفة."
        )
        request.session['cart'] = cart
        return redirect('orders:cart_view')

    # Check the existing quantity plus the new quantity.
    current_quantity = cart.get(str(produce.id), 0)
    total_quantity = current_quantity + quantity

    if total_quantity > produce.available_quantity:
        messages.error(
            request,
            f"الكمية المطلوبة غير متوفرة. "
            f"المتاح حالياً: {produce.available_quantity}."
        )
        request.session['cart'] = cart
        return redirect(
            'farms:produce_detail',
            produce_id=produce.id
        )

    cart[str(produce.id)] = total_quantity
    request.session['cart'] = cart

    messages.success(request, "تمت إضافة المحصول إلى السلة بنجاح.")
    return redirect('orders:cart_view')


@login_required
def cart_view(request):
    """Display the cart and create an order safely at checkout."""

    cart = request.session.get('cart', {})

    if not isinstance(cart, dict):
        cart = {}

    cart_items = []
    total_amount = 0
    cleaned_cart = {}

    for produce_id, quantity in cart.items():
        try:
            produce_id = int(produce_id)
            quantity = int(quantity)
        except (TypeError, ValueError):
            continue

        if quantity <= 0:
            continue

        produce = Produce.objects.filter(
            id=produce_id,
            is_active=True
        ).first()

        if produce is None:
            continue

        cleaned_cart[str(produce.id)] = quantity
        subtotal = produce.price * quantity
        total_amount += subtotal

        cart_items.append({
            'produce': produce,
            'quantity': quantity,
            'subtotal': subtotal,
        })

    cart = cleaned_cart
    request.session['cart'] = cart

    # Prevent checkout if an older session already contains
    # products from multiple farms.
    farm_ids = {
        item['produce'].farm_id
        for item in cart_items
    }

    if len(farm_ids) > 1:
        request.session['cart'] = {}
        messages.error(
            request,
            "كانت السلة تحتوي منتجات من مزارع مختلفة. "
            "تم إفراغ السلة لمنع إنشاء طلب غير صحيح. "
            "يرجى إضافة منتجات من مزرعة واحدة فقط."
        )
        return redirect('orders:cart_view')

    form = OrderCheckoutForm(request.POST or None)

    if request.method == 'POST':
        if not cart_items:
            messages.error(request, "سلة الحجوزات فارغة.")
            return redirect('orders:cart_view')

        if form.is_valid():
            try:
                with transaction.atomic():
                    # Fetch current product data from the database.
                    product_ids = [
                        item['produce'].id
                        for item in cart_items
                    ]

                    products = Produce.objects.filter(
                        id__in=product_ids,
                        is_active=True
                    ).order_by('id')

                    products_by_id = {
                        product.id: product
                        for product in products
                    }

                    if len(products_by_id) != len(product_ids):
                        raise CheckoutError(
                            "أحد المنتجات لم يعد متاحاً. راجع السلة."
                        )

                    current_farm_ids = {
                        product.farm_id
                        for product in products_by_id.values()
                    }

                    if len(current_farm_ids) != 1:
                        raise CheckoutError(
                            "يجب أن تحتوي السلة على منتجات من مزرعة واحدة."
                        )

                    # Reserve stock with a conditional database update.
                    # This prevents stock from going below zero when
                    # simultaneous checkout requests occur.
                    for item in cart_items:
                        product_id = item['produce'].id
                        quantity = item['quantity']

                        updated_rows = Produce.objects.filter(
                            id=product_id,
                            is_active=True,
                            available_quantity__gte=quantity
                        ).update(
                            available_quantity=(
                                F('available_quantity') - quantity
                            )
                        )

                        if updated_rows != 1:
                            raise CheckoutError(
                                f"الكمية المطلوبة من "
                                f"{products_by_id[product_id].name} "
                                f"لم تعد متوفرة. راجع السلة."
                            )

                    # Recalculate the total using current database prices.
                    total_amount = sum(
                        (
                            products_by_id[item['produce'].id].price
                            * item['quantity']
                        )
                        for item in cart_items
                    )

                    farm = next(iter(products_by_id.values())).farm

                    order = Order.objects.create(
                        customer=request.user,
                        farm=farm,
                        total_amount=total_amount,
                        pickup_date=form.cleaned_data['pickup_date'],
                        pickup_time=form.cleaned_data['pickup_time'],
                        pickup_location=form.cleaned_data['pickup_location'],
                        notes=form.cleaned_data['notes'],
                        status='pending'
                    )

                    for item in cart_items:
                        product = products_by_id[item['produce'].id]

                        OrderItem.objects.create(
                            order=order,
                            produce=product,
                            quantity=item['quantity'],
                            unit_price=product.price
                        )

                # Clear the cart only after the database transaction succeeds.
                request.session['cart'] = {}

                messages.success(
                    request,
                    f"تم إرسال طلب الحجز بنجاح برقم #{order.id}! "
                    "يمكنك متابعة حالته من صفحة طلباتي."
                )
                return redirect('orders:my_orders')

            except CheckoutError as error:
                messages.error(request, str(error))

    context = {
        'cart_items': cart_items,
        'total_amount': total_amount,
        'form': form,
    }

    return render(request, 'cart.html', context)



@login_required
def my_orders_view(request):
    orders = Order.objects.filter(
        customer=request.user
    ).select_related(
        'farm',
        'farm__farmer',
        'farm__farmer__profile',
    ).prefetch_related(
        'items__produce'
    ).order_by('-created_at')

    return render(request, 'my_orders.html', {
        'orders': orders
    })




@login_required
def farmer_orders_view(request):
    if (
        not hasattr(request.user, 'profile')
        or request.user.profile.role != 'farmer'
    ):
        messages.error(
            request,
            "غير مسموح لك بالدخول، هذه الصفحة خاصة بالمزارعين."
        )
        return redirect('core:home')

    farms = request.user.farms.all()

    orders = Order.objects.filter(
        farm__in=farms
    ).select_related(
        'customer',
        'customer__profile',
        'farm',
    ).prefetch_related(
        'items__produce'
    ).order_by('-created_at')

    status_filter = request.GET.get('status')

    if status_filter in dict(Order.STATUS_CHOICES):
        orders = orders.filter(status=status_filter)

    return render(request, 'farmer_orders.html', {
        'orders': orders
    })


@login_required
@require_POST
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if (
        not hasattr(request.user, 'profile')
        or request.user.profile.role != 'farmer'
        or order.farm.farmer_id != request.user.id
    ):
        messages.error(
            request,
            "غير مسموح لك بتعديل هذا الطلب."
        )
        return redirect('core:home')

    # Only allow valid forward transitions.
    allowed_transitions = {
        'pending': {'confirmed', 'cancelled'},
        'confirmed': {'ready_for_pickup', 'cancelled'},
        'ready_for_pickup': {'completed'},
        'completed': set(),
        'cancelled': set(),
    }

    new_status = request.POST.get('status')
    allowed_next_statuses = allowed_transitions.get(
        order.status,
        set()
    )

    if new_status not in allowed_next_statuses:
        messages.error(
            request,
            "انتقال حالة الطلب غير مسموح."
        )
        return redirect('orders:farmer_orders')

    order.status = new_status
    order.save(update_fields=['status', 'updated_at'])

    messages.success(
        request,
        f"تم تحديث حالة الطلب #{order.id} بنجاح."
    )

    return redirect('orders:farmer_orders')
