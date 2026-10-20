from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .forms import UserRegistrationForm
from .models import UserProfile

def register_view(request):
    """
    Handle user registration and automatically create a corresponding UserProfile.
    """
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            role = form.cleaned_data.get('role')
            phone = form.cleaned_data.get('phone')
            location = form.cleaned_data.get('location')

            # Check if username or email already exists
            if User.objects.filter(username=username).exists():
                messages.error(request, "اسم المستخدم مستخدم مسبقاً.")
                return redirect('register')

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
            return redirect('login')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """
    Handle user login and redirect based on role.
    """
    if request.method == 'POST':
        email_or_username = request.POST.get('username')
        password = request.POST.get('password')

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
                    return redirect('farmer_dashboard')
                elif profile.role == 'admin':
                    return redirect('admin_dashboard')
                else:
                    return redirect('home')
            except UserProfile.DoesNotExist:
                return redirect('home')
        else:
            messages.error(request, "بيانات تسجيل الدخول غير صحيحة.")
            return redirect('login')

    return render(request, 'accounts/login.html')


def logout_view(request):
    """
    Handle user logout and clear session.
    """
    logout(request)
    messages.info(request, "تم تسجيل الخروج بنجاح.")
    return redirect('home')
