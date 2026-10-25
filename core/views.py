from django.shortcuts import render, redirect
from django.contrib import messages
from farms.models import Produce
from opportunities.models import Opportunity
from .models import ContactMessage
from django.conf import settings
from django.core.mail import EmailMessage
import logging
logger = logging.getLogger(__name__)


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
    Handles the Contact Us form, saves messages,
    and emails them to the administrator.
    """
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        if not name or not email or not subject or not message:
            messages.error(
                request,
                'جميع الحقول مطلوبة، يرجى ملء كافة البيانات.'
            )
            return render(request, 'contact.html')

        if not settings.CONTACT_EMAIL:
            ContactMessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message,
            )
            messages.error(
                request,
                'تم حفظ رسالتك، لكن بريد الإدارة غير مُعدّ بعد.'
            )
            return redirect('core:contact')

        ContactMessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message,
        )

        email_body = (
            f"اسم المرسل: {name}\n"
            f"البريد الإلكتروني: {email}\n\n"
            f"موضوع الرسالة: {subject}\n\n"
            f"نص الرسالة:\n{message}"
        )

        try:
            email_message = EmailMessage(
                subject=f'[حصادنا المحلي] {subject}',
                body=email_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[settings.CONTACT_EMAIL],
                reply_to=[email],)
            
            sent_count = email_message.send(fail_silently=False)

            if sent_count == 1:
                messages.success(
                    request,
                    'تم إرسال رسالتك بنجاح! سنقوم بالرد عليك في أقرب وقت.'
                )
            else:
                messages.error(
                    request,
                    'تم حفظ رسالتك، لكن تعذّر تأكيد إرسال البريد الإلكتروني.'
                )

        except Exception:
            logger.exception("Failed to send contact form email")
            messages.error(
                request,
                'تم حفظ رسالتك، لكن تعذّر إرسال البريد الإلكتروني. '
                'يرجى المحاولة لاحقاً.'
            )

        return redirect('core:contact')

    return render(request, 'contact.html')