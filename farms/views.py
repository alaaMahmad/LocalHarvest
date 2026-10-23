from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Produce, Farm
from .forms import ProduceForm, FarmForm
from orders.models import Order
from opportunities.models import Opportunity, OpportunityApplication
from django.contrib import messages

def produce_list_view(request):
    """
    Display list of active produces with search and filter capabilities (by category, governorate, season).
    """
    produces = Produce.objects.filter(is_active=True).select_related('farm')
    
    query = request.GET.get('q', '').strip()
    if query:
        produces = produces.filter(name__icontains=query) | produces.filter(farm__name__icontains=query)
        
    category = request.GET.get('category')
    if category:
        produces = produces.filter(category=category)
        
    governorate = request.GET.get('governorate')
    if governorate:
        produces = produces.filter(farm__governorate=governorate)
        
    season = request.GET.get('season')
    if season:
        produces = produces.filter(season__icontains=season)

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
    
    produces = farm.produce_set.filter(is_active=True) if hasattr(farm, 'produce_set') else Produce.objects.filter(farm=farm, is_active=True)
    opportunities = farm.opportunity_set.all() if hasattr(farm, 'opportunity_set') else Opportunity.objects.filter(farm=farm)
    
    context = {
        'farm': farm,
        'produces': produces,
        'opportunities': opportunities,
    }
    return render(request, 'farm_detail.html', context)

@login_required
def farmer_dashboard_view(request):
    """
    Display the dashboard for logged-in farmers with their statistics and farms (approved and pending).
    """
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'farmer':
        messages.error(request, "غير مسموح لك بالدخول، هذه الصفحة خاصة بالمزارعين.")
        return redirect('core:home')

    # All farms belonging to this farmer (approved & pending)
    farmer_farms = Farm.objects.filter(farmer=request.user).order_by('-created_at')

    produces = Produce.objects.filter(farm__farmer=request.user)
    orders = Order.objects.filter(farm__farmer=request.user)
    volunteers = OpportunityApplication.objects.filter(
        opportunity__farm__farmer=request.user,
        status='Accepted'
    ).values('volunteer').distinct()

    context = {
        'produce_count': produces.count(),
        'produces': produces,
        'order_count': orders.count(),
        'volunteer_count': volunteers.count(),
        'farms': farmer_farms,
    }

    return render(request, 'farmer_dashboard.html', context)

@login_required
def add_produce_view(request, farm_id):
    """
    Allow farmers to add a new produce item to their approved farm.
    """
    if not hasattr(request.user, 'profile'):
        return redirect('core:home')

    if request.user.profile.role != 'farmer':
        return redirect('core:home')

    farm = get_object_or_404(
        Farm,
        id=farm_id,
        farmer=request.user,
        is_approved=True
    )

    form = ProduceForm()

    if request.method == 'POST':
        form = ProduceForm(request.POST)

        if form.is_valid():
            produce = form.save(commit=False)
            produce.farm = farm
            produce.save()
            return redirect('farms:farmer_dashboard')

    context = {
        'form': form,
        'farm': farm,
    }

    return render(request, 'produce_form.html', context)

@login_required
def add_farm_view(request):
    """
    Allow farmers to submit a new farm profile for admin approval.
    """
    if not hasattr(request.user, 'profile'):
        return redirect('core:home')

    if request.user.profile.role != 'farmer':
        return redirect('core:home')

    form = FarmForm()

    if request.method == 'POST':
        form = FarmForm(request.POST)

        if form.is_valid():
            farm = form.save(commit=False)
            farm.farmer = request.user
            farm.is_approved = False
            farm.save()
            return redirect('farms:farmer_dashboard')

    context = {
        'form': form,
    }

    return render(request, 'farm_form.html', context)


@login_required
def admin_dashboard_view(request):
    """
    Display the admin dashboard with platform statistics, pending farm approvals,
    and system moderation tools.
    """
    is_admin = request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.role == 'admin')
    if not is_admin:
        messages.error(request, "غير مسموح لك بالدخول، هذه الصفحة خاصة بمدير النظام.")
        return redirect('core:home')

    pending_farms = Farm.objects.filter(is_approved=False).select_related('farmer')
    total_farmers = Farm.objects.values('farmer').distinct().count()
    total_produces = Produce.objects.filter(is_active=True).count()
    total_opportunities = Opportunity.objects.filter(status='Open').count()
    all_produces = Produce.objects.select_related('farm')[:10]

    context = {
        'pending_farms': pending_farms,
        'total_farmers': total_farmers,
        'total_produces': total_produces,
        'total_opportunities': total_opportunities,
        'all_produces': all_produces,
    }

    return render(request, 'admin_dashboard.html', context)


@login_required
def approve_farm_view(request, farm_id):
    """
    Handle approving a farm registration request by the administrator.
    """
    is_admin = request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.role == 'admin')
    if not is_admin:
        messages.error(request, "غير مسموح لك بهذا الإجراء.")
        return redirect('core:home')

    farm = get_object_or_404(Farm, id=farm_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'approve':
            farm.is_approved = True
            farm.save()
            messages.success(request, f"تم اعتماد المزرعة '{farm.name}' بنجاح.")
        elif action == 'reject':
            farm.delete()
            messages.success(request, f"تم رفض طلب المزرعة وإزالته.")

    return redirect('farms:admin_dashboard')