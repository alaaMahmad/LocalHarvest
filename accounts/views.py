from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import UserProfile

def register_view(request):
    """
    Handle user registration and automatically create a corresponding UserProfile.
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        role = request.POST.get('role', 'customer')
        phone = request.POST.get('phone', '')
        location = request.POST.get('location', '')

        # Basic validation
        if not username or not email or not password:
            messages.error(request, "جميع الحقول الإجبارية مطلوبة.")
            return redirect('accounts:register')

        if password != confirm_password:
            messages.error(request, "كلمتا المرور غير متطابقتان.")
            return redirect('accounts:register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "اسم المستخدم مستخدم مسبقاً.")
            return redirect('accounts:register')

        if User.objects.filter(email=email).exists():
            messages.error(request, "البريد الإلكتروني مستخدم مسبقاً.")
            return redirect('accounts:register')

        # Create base user
        user = User.objects.create_user(username=username, email=email, password=password)
        
        # Create user profile with role
        UserProfile.objects.create(
            user=user,
            role=role,
            phone=phone,
            location=location,
            is_approved_farmer=True if role == 'customer' else False
        )

        messages.success(request, "تم إنشاء الحساب بنجاح! يمكنك تسجيل الدخول الآن.")
        return redirect('accounts:login')
        
    return render(request, 'accounts/register.html')


def login_view(request):
    """
    Handle user login and redirect based on role.
    """
    if request.method == 'POST':
        email_or_username = request.POST.get('username')
        password = request.POST.get('password')

        if not email_or_username or not password:
            messages.error(request, "يرجى إدخال البريد الإلكتروني وكلمة المرور.")
            return redirect('accounts:login')

        # Allow login via username or email
        user = authenticate(request, username=email_or_username, password=password)
        if not user:
            try:
                user_obj = User.objects.get(email=email_or_username)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                user = None

        if user is not None:
            login(request, user)
            messages.success(request, "مرحباً بك مجدداً!")
            
            # Redirect based on user role
            try:
                profile = user.profile
                if profile.role == 'farmer':
                    return redirect('home') 
                elif profile.role == 'admin':
                    return redirect('home') 
                else:
                    return redirect('home')
            except UserProfile.DoesNotExist:
                return redirect('home')
        else:
            messages.error(request, "بيانات تسجيل الدخول غير صحيحة.")
            return redirect('accounts:login')

    return render(request, 'accounts/login.html')


def logout_view(request):
    """
    Handle user logout.
    """
    logout(request)
    messages.info(request, "تم تسجيل الخروج بنجاح.")
    return redirect('home')
