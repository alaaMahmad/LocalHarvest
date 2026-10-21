from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Produce, Farm
@login_required
def add_to_cart_view(request, produce_id):
    """
    Handle adding a produce item to the session-based cart.
    """
    produce = get_object_or_404(Produce, id=produce_id, is_active=True)
    if request.method == 'POST':
        try:
            quantity = int(request.POST.get('quantity', 1))
        except ValueError:
            quantity = 1
            
        # التحقق من أن الكمية المطلوبة لا تتجاوز الكمية المتاحة
        if quantity > produce.available_quantity:
            quantity = produce.available_quantity

        cart = request.session.get('cart', {})
        str_id = str(produce_id)
        
        if str_id in cart:
            cart[str_id] += quantity
        else:
            cart[str_id] = quantity
            
        request.session['cart'] = cart
        
    return redirect('farms:produce_detail', produce_id=produce_id)

@login_required
def cart_detail_view(request):
    """
    Display the contents of the session-based cart and handle checkout creation.
    """
    cart = request.session.get('cart', {})
    cart_items = []
    total_amount = 0
    
    for produce_id, quantity in cart.items():
        produce = get_object_or_404(Produce, id=produce_id, is_active=True)
        subtotal = produce.price * quantity
        total_amount += subtotal
        cart_items.append({
            'produce': produce,
            'quantity': quantity,
            'subtotal': subtotal
        })
        
    context = {
        'cart_items': cart_items,
        'total_amount': total_amount,
    }
    return render(request, 'cart.html', context)

def produce_list_view(request):
    """
    Display list of active produces with search and filter capabilities (by category, governorate, season).
    """
    produces = Produce.objects.filter(is_active=True).select_related('farm')
    
    # Search query
    query = request.GET.get('q', '').strip()
    if query:
        produces = produces.filter(name__icontains=query) | produces.filter(farm__name__icontains=query)
        
    # Filters
    category = request.GET.get('category')
    if category:
        produces = produces.filter(category=category)
        
    governorate = request.GET.get('governorate')
    if governorate:
        produces = produces.filter(farm__governorate=governorate)
        
    season = request.GET.get('season')
    if season:
        produces = produces.filter(season__icontains=season)

    # Distinct categories and governorates for filter dropdowns
    categories = Produce.objects.values_list('category', flat=True).distinct()
    governorates = Farm.objects.values_list('governorate', flat=True).distinct()
    seasons = Produce.objects.values_list('season', flat=True).distinct()

    context = {
        'produces': produces,
        'categories': categories,
        'governorates': governorates,
        'seasons': seasons,
        'selected_query': query,
    }
    return render(request, 'produce_list.html', context)


def produce_detail_view(request, produce_id):
    """
    Display detailed information for a specific produce item.
    """
    produce = get_object_or_404(Produce, id=produce_id, is_active=True)
    context = {
        'produce': produce,
    }
    return render(request, 'produce_detail.html', context)


def farm_detail_view(request, farm_id):
    """
    Display detailed information for a specific farm, its active produces, and opportunities.
    """
    farm = get_object_or_404(Farm, id=farm_id, is_approved=True)
    produces = farm.produces.filter(is_active=True)
    opportunities = farm.opportunities.all()
    
    context = {
        'farm': farm,
        'produces': produces,
        'opportunities': opportunities,
    }
    return render(request, 'farm_detail.html', context)