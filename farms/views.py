from django.shortcuts import render, get_object_or_404
from .models import Produce, Farm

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