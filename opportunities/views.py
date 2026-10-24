from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from .models import Opportunity, OpportunityApplication
from farms.models import Farm
from .forms import OpportunityForm


def opportunity_list_view(request):
    """Display open opportunities with search and filter options."""
    opportunities = Opportunity.objects.filter(
        status='Open'
    ).select_related('farm')

    opp_type = request.GET.get('type')
    if opp_type:
        opportunities = opportunities.filter(opportunity_type=opp_type)

    governorate = request.GET.get('governorate')
    if governorate:
        opportunities = opportunities.filter(governorate=governorate)

    governorates = Opportunity.objects.values_list(
        'governorate', flat=True
    ).distinct()

    context = {
        'opportunities': opportunities,
        'governorates': governorates,
    }
    return render(request, 'opportunity_list.html', context)


def opportunity_detail_view(request, opportunity_id):
    """Display details for an agricultural opportunity."""
    opportunity = get_object_or_404(
        Opportunity, id=opportunity_id
    )

    user_applied = False
    if request.user.is_authenticated:
        user_applied = OpportunityApplication.objects.filter(
            opportunity=opportunity,
            volunteer=request.user,
        ).exists()

    context = {
        'opportunity': opportunity,
        'user_applied': user_applied,
    }
    return render(request, 'opportunity_detail.html', context)


@login_required
def apply_opportunity(request, opportunity_id):
    """Apply to an open opportunity with duplicate and capacity checks."""
    opportunity = get_object_or_404(
        Opportunity,
        id=opportunity_id,
        status='Open',
    )

    profile = getattr(request.user, 'profile', None)

    if profile and profile.role == 'farmer':
        messages.error(
            request,
            "المزارعون لا يمكنهم التقديم على فرص المساعدة."
        )
        return redirect(
            'opportunities:opportunity_detail',
            opportunity_id=opportunity.id,
        )

    if OpportunityApplication.objects.filter(
        opportunity=opportunity,
        volunteer=request.user,
    ).exists():
        messages.warning(
            request,
            "لقد قمت مسبقاً بالتقديم لهذه الفرصة."
        )
        return redirect(
            'opportunities:opportunity_detail',
            opportunity_id=opportunity.id,
        )

    if opportunity.available_slots <= 0:
        messages.error(
            request,
            "عذراً، اكتملت السعة الاستيعابية لهذه الفرصة."
        )
        return redirect(
            'opportunities:opportunity_detail',
            opportunity_id=opportunity.id,
        )

    if request.method == 'POST':
        note = request.POST.get('note', '')

        OpportunityApplication.objects.create(
            opportunity=opportunity,
            volunteer=request.user,
            status='Pending',
            note=note,
        )

        opportunity.available_slots -= 1
        opportunity.save()

        messages.success(
            request,
            "تم إرسال طلب مشاركتك بنجاح! ينتظر موافقة المزارع."
        )
        return redirect('opportunities:my_participation')

    return redirect(
        'opportunities:opportunity_detail',
        opportunity_id=opportunity.id,
    )


@login_required
def my_participation_view(request):
    """Display the logged-in user's opportunity applications."""
    applications = OpportunityApplication.objects.filter(
        volunteer=request.user
    ).select_related(
        'opportunity',
        'opportunity__farm',
    )

    return render(
        request,
        'my_participation.html',
        {'applications': applications},
    )


@login_required
def add_opportunity_view(request):
    """Allow approved farmers to create opportunities."""
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'farmer':
        messages.error(
            request,
            "غير مسموح لك بالدخول، هذه الصفحة خاصة بالمزارعين."
        )
        return redirect('core:home')

    farmer_farms = Farm.objects.filter(
        farmer=request.user,
        is_approved=True,
    )

    if not farmer_farms.exists():
        messages.error(
            request,
            "يجب أن تمتلك مزرعة معتمدة أولاً قبل إضافة فرص المساعدة."
        )
        return redirect('farms:farmer_dashboard')

    if request.method == 'POST':
        form = OpportunityForm(request.POST)
        farm_id = request.POST.get('farm_id')

        if form.is_valid():
            farm = get_object_or_404(
                Farm,
                id=farm_id,
                farmer=request.user,
                is_approved=True,
            )

            opportunity = form.save(commit=False)
            opportunity.farm = farm
            opportunity.available_slots = opportunity.capacity
            opportunity.save()

            messages.success(
                request,
                "تم إضافة فرصة المساعدة بنجاح!"
            )
            return redirect('opportunities:opportunity_list')
    else:
        form = OpportunityForm()

    context = {
        'form': form,
        'farmer_farms': farmer_farms,
    }
    return render(request, 'opportunity_form.html', context)


def _is_admin_user(user):
    """Check administrator permissions."""
    profile = getattr(user, 'profile', None)
    return user.is_superuser or (
        profile is not None and profile.role == 'admin'
    )


def _opportunity_has_applications(opportunity):
    """Check whether an opportunity has application records."""
    return OpportunityApplication.objects.filter(
        opportunity=opportunity
    ).exists()


@login_required
@require_POST
def delete_opportunity_view(request, opportunity_id):
    """Allow a farmer to delete their opportunity only if it has no applications."""
    profile = getattr(request.user, 'profile', None)

    if not profile or profile.role != 'farmer':
        messages.error(request, "غير مسموح لك بهذا الإجراء.")
        return redirect('core:home')

    opportunity = get_object_or_404(
        Opportunity,
        id=opportunity_id,
        farm__farmer=request.user,
    )

    if _opportunity_has_applications(opportunity):
        messages.error(
            request,
            "لا يمكن حذف هذه الفرصة لوجود طلبات مشاركة مرتبطة بها."
        )
        return redirect('farms:farmer_dashboard')

    title = opportunity.title
    opportunity.delete()

    messages.success(
        request,
        f"تم حذف الفرصة '{title}' بنجاح."
    )
    return redirect('farms:farmer_dashboard')


@login_required
@require_POST
def admin_delete_opportunity_view(request, opportunity_id):
    """Allow admins to delete an opportunity only if it has no applications."""
    if not _is_admin_user(request.user):
        messages.error(request, "غير مسموح لك بهذا الإجراء.")
        return redirect('core:home')

    opportunity = get_object_or_404(
        Opportunity,
        id=opportunity_id,
    )

    if _opportunity_has_applications(opportunity):
        messages.error(
            request,
            "لا يمكن حذف فرصة المساعدة لوجود طلبات مشاركة مرتبطة بها."
        )
        return redirect('farms:admin_dashboard')

    title = opportunity.title
    opportunity.delete()

    messages.success(
        request,
        f"تم حذف فرصة المساعدة '{title}' بنجاح."
    )
    return redirect('farms:admin_dashboard')
