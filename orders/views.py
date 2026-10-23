from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from farms.models import Produce, Farm
from .models import Order, OrderItem
from .forms import OrderCheckoutForm

@login_required
def add_to_cart(request, produce_id):
    """
    Add a produce item to the session-based cart, ensuring farmers cannot buy their own produce.
    """
    produce = get_object_or_404(Produce, id=produce_id, is_active=True)
    
    # منع المزارع من حجز منتجات مزرعته الخاصة
    if hasattr(request.user, 'profile') and request.user.profile.role == 'farmer':
        if produce.farm.farmer == request.user:
            messages.error(request, "عذراً، لا يمكنك حجز أو شراء محاصيل من مزرعتك الخاصة.")
            return redirect('farms:produce_detail', produce_id=produce.id)

    quantity = int(request.POST.get('quantity', 1))

    if quantity > produce.available_quantity:
        messages.error(request, f"الكمية المطلوبة غير متوفرة. المتاح حالياً: {produce.available_quantity}")
        return redirect('farms:produce_detail', produce_id=produce.id)

    cart = request.session.get('cart', {})
    str_id = str(produce_id)
    if str_id in cart:
        cart[str_id] += quantity
    else:
        cart[str_id] = quantity

    request.session['cart'] = cart
    messages.success(request, "تمت إضافة المحصول إلى سلة الحجوزات بنجاح.")
    return redirect('orders:cart_view')

@login_required
def cart_view(request):
    """
    Display items in the session cart and handle order checkout (cash on pickup).
    """
    cart = request.session.get('cart', {})
    cart_items = []
    total_amount = 0
    farm_obj = None

    for produce_id, qty in cart.items():
        try:
            produce = Produce.objects.get(id=produce_id, is_active=True)
            subtotal = produce.price * qty
            total_amount += subtotal
            cart_items.append({
                'produce': produce,
                'quantity': qty,
                'subtotal': subtotal,
            })
            if not farm_obj:
                farm_obj = produce.farm
        except Produce.DoesNotExist:
            continue

    form = OrderCheckoutForm(request.POST or None)

    if request.method == 'POST':
        if not cart_items:
            messages.error(request, "سلة الحجوزات فارغة.")
            return redirect('orders:cart_view')

        if form.is_valid():
            farm = farm_obj
            try:
                with transaction.atomic():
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
                        produce = item['produce']
                        qty = item['quantity']
                        if qty > produce.available_quantity:
                            messages.error(request, f"عذراً، الكمية غير متوفرة حالياً للمنتج: {produce.name}")
                            raise ValueError("Overbooking prevention")

                        OrderItem.objects.create(
                            order=order,
                            produce=produce,
                            quantity=qty,
                            unit_price=produce.price
                        )
                        produce.available_quantity -= qty
                        produce.save()

                    request.session['cart'] = {}
                    messages.success(request, f"تم إرسال طلب الحجز بنجاح برقم #{order.id}! يمكنك متابعة حالته من صفحة طلباتي.")
                    return redirect('orders:my_orders')
            except ValueError:
                # Catch custom overbooking or transaction errors and re-render cart
                pass

    context = {
        'cart_items': cart_items,
        'total_amount': total_amount,
        'form': form,
    }
    return render(request, 'cart.html', context)


@login_required
def my_orders_view(request):
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    context = {'orders': orders}
    return render(request, 'my_orders.html', context)


@login_required
def farmer_orders_view(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'farmer':
        messages.error(request, "غير مسموح لك بالدخول، هذه الصفحة خاصة بالمزارعين.")
        return redirect('core:home')

    farms = request.user.farms.all()
    orders = Order.objects.filter(farm__in=farms).order_by('-created_at')

    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)

    context = {'orders': orders}
    return render(request, 'farmer_orders.html', context)


@login_required
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if not hasattr(request.user, 'profile') or request.user.profile.role != 'farmer' or order.farm.farmer != request.user:
        messages.error(request, "غير مسموح لك بتعديل هذا الطلب.")
        return redirect('core:home')

    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES).keys():
            order.status = new_status
            order.save()
            messages.success(request, f"تم تحديث حالة الطلب #{order.id} بنجاح.")
        else:
            messages.error(request, "حالة غير صالحة.")

    return redirect('orders:farmer_orders')