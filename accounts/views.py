from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import UserProfile
from .forms import UserRegistrationForm, ProfileUpdateForm
from django.http import JsonResponse, HttpResponseForbidden
from django.contrib.auth.decorators import login_required

def register_view(request):
    """
    Handle user registration using UserRegistrationForm and automatically create a corresponding UserProfile.
    """
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            role = form.cleaned_data.get('role', 'customer')
            phone = form.cleaned_data.get('phone', '')
            location = form.cleaned_data.get('location', '')

            # Check if username already exists
            if User.objects.filter(username=username).exists():
                messages.error(request, "اسم المستخدم مستخدم مسبقاً، يرجى اختيار اسم آخر.")
                return render(request, 'register.html', {'form': form})

            # Check if email already exists
            if User.objects.filter(email=email).exists():
                messages.error(request, "البريد الإلكتروني مسجل مسبقاً.")
                return render(request, 'register.html', {'form': form})

            # Create user
            user = User.objects.create_user(username=username, email=email, password=password)
            
            # Create profile
            UserProfile.objects.create(
                user=user,
                role=role,
                phone=phone,
                location=location,
                is_approved_farmer=True if role == 'customer' else False
            )

            messages.success(request, "تم إنشاء الحساب بنجاح! يمكنك تسجيل الدخول الآن.")
            return redirect('accounts:login')
        else:
            # Show specific form validation errors
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"خطأ في الحقل {field}: {error}")
    else:
        form = UserRegistrationForm()

    return render(request, 'register.html', {'form': form})


def login_view(request):
    """
    Handle user login and redirect based on role.
    """
    if request.method == 'POST':
        email_or_username = request.POST.get('username')
        password = request.POST.get('password')

        if not email_or_username or not password:
            messages.error(request, "يرجى إدخال البريد الإلكتروني أو اسم المستخدم وكلمة المرور.")
            return redirect('accounts:login')

        user = authenticate(request, username=email_or_username, password=password)
        if not user:
            try:
                user_obj = User.objects.get(email=email_or_username)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                user = None

        if user is not None:
            login(request, user)
            messages.success(request, "مرحباً بك مجدداً")
            return redirect('core:home')
        else:
            messages.error(request, "بيانات تسجيل الدخول غير صحيحة.")
            return redirect('accounts:login')

    return render(request, 'login.html')


def logout_view(request):
    """
    Handle user logout.
    """
    logout(request)
    messages.info(request, "تم تسجيل الخروج بنجاح.")
    return redirect('core:home')



@login_required
def profile_edit_view(request):
    """Display and update the authenticated user's profile."""

    profile = getattr(request.user, "profile", None)

    if not request.user.is_superuser:
        if profile is None or profile.role not in ("customer", "farmer", "admin"):
            return HttpResponseForbidden(
                "لا تملك صلاحية تعديل هذا الملف الشخصي."
            )

    if request.method == "POST":
        form = ProfileUpdateForm(
            request.POST,
            user=request.user,
        )

        if form.is_valid():
            request.user.username = form.cleaned_data["username"]
            request.user.email = form.cleaned_data["email"]
            request.user.save(update_fields=["username", "email"])

            if profile is None:
                profile = UserProfile.objects.create(
                    user=request.user,
                    role="admin",
                )

            profile.phone = form.cleaned_data["phone"]
            profile.location = form.cleaned_data["location"]
            profile.save(
                update_fields=["phone", "location", "updated_at"]
            )

            return JsonResponse({
                "success": True,
                "message": "تم تحديث الملف الشخصي بنجاح.",
                "username": request.user.username,
            })

        errors = {
            field: list(field_errors)
            for field, field_errors in form.errors.items()
        }

        return JsonResponse({
            "success": False,
            "message": "يرجى تصحيح الأخطاء الموضحة أدناه.",
            "errors": errors,
        }, status=400)

    initial = {
        "username": request.user.username,
        "email": request.user.email,
        "phone": profile.phone or "" if profile else "",
        "location": profile.location or "" if profile else "",
    }

    form = ProfileUpdateForm(
        user=request.user,
        initial=initial,
    )

    return render(
        request,
        "profile_edit.html",
        {"form": form},
    )
