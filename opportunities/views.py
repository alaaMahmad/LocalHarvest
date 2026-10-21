from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Opportunity, OpportunityApplication

def opportunity_list_view(request):
    """
    Display open agricultural opportunities with search and filter options.
    """
    opportunities = Opportunity.objects.filter(status='Open').select_related('farm')
    
    opp_type = request.GET.get('type')
    if opp_type:
        opportunities = opportunities.filter(opportunity_type=opp_type)
        
    governorate = request.GET.get('governorate')
    if governorate:
        opportunities = opportunities.filter(governorate=governorate)

    governorates = Opportunity.objects.values_list('governorate', flat=True).distinct()

    context = {
        'opportunities': opportunities,
        'governorates': governorates,
    }
    return render(request, 'opportunity_list.html', context)


def opportunity_detail_view(request, opportunity_id):
    """
    Display detailed information for a specific agricultural opportunity.
    """
    opportunity = get_object_or_404(Opportunity, id=opportunity_id)
    user_applied = False
    if request.user.is_authenticated:
        user_applied = OpportunityApplication.objects.filter(opportunity=opportunity, volunteer=request.user).exists()

    context = {
        'opportunity': opportunity,
        'user_applied': user_applied,
    }
    return render(request, 'opportunity_detail.html', context)


@login_required
def apply_opportunity(request, opportunity_id):
    """
    Handle volunteer / reward opportunity application with capacity & duplicate checks.
    """
    opportunity = get_object_or_404(Opportunity, id=opportunity_id, status='Open')

    # Check if user already applied
    if OpportunityApplication.objects.filter(opportunity=opportunity, volunteer=request.user).exists():
        messages.warning(request, "لقد قمت مسبقاً بالتقديم لهذه الفرصة.")
        return redirect('opportunities:opportunity_detail', opportunity_id=opportunity.id)

    # Check available slots
    if opportunity.available_slots <= 0:
        messages.error(request, "عذراً، اكتملت السعة الاستيعابية لهذه الفرصة.")
        return redirect('opportunities:opportunity_detail', opportunity_id=opportunity.id)

    if request.method == 'POST':
        note = request.POST.get('note', '')
        
        OpportunityApplication.objects.create(
            opportunity=opportunity,
            volunteer=request.user,
            status='Pending',
            note=note
        )

        # Decrement available slots
        opportunity.available_slots -= 1
        opportunity.save()

        messages.success(request, "تم إرسال طلب مشاركتك بنجاح! ينتظر موافقة المزارع.")
        return redirect('opportunities:my_participation')

    return redirect('opportunities:opportunity_detail', opportunity_id=opportunity.id)


@login_required
def my_participation_view(request):
    """
    Display user's opportunity applications and participation records.
    """
    applications = OpportunityApplication.objects.filter(volunteer=request.user).select_related('opportunity', 'opportunity__farm')
    context = {
        'applications': applications,
    }
    return render(request, 'my_participation.html', context)