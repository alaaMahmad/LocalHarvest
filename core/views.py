from django.shortcuts import render, redirect
from django.contrib import messages
from farms.models import Produce
from opportunities.models import Opportunity
from .models import ContactMessage


def home_view(request):
    """
    Renders the Home page with featured active produce items 
    and upcoming open opportunities as specified in Wireframe 01.
    """
    featured_produces = Produce.objects.filter(is_active=True).select_related('farm')[:4]
    upcoming_opportunities = Opportunity.objects.filter(status='Open').select_related('farm')[:2]

    context = {
        'featured_produces': featured_produces,
        'upcoming_opportunities': upcoming_opportunities,
    }
    return render(request, 'home.html', context)


def about_view(request):
    """
    Renders the About Us page (من نحن).
    """
    return render(request, 'about.html')


def contact_view(request):
    """
    Renders and handles the Contact Us page (اتصل بنا) form submission.
    """
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        if not name or not email or not subject or not message:
            messages.error(request, 'جميع الحقول مطلوبة، يرجى ملء كافة البيانات.')
        else:
            ContactMessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message
            )
            messages.success(request, 'تم إرسال رسالتك بنجاح! سنقوم بالرد عليك في أقرب وقت.')
            return redirect('core:contact')

    return render(request, 'contact.html')