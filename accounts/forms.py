
import re
from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import UserProfile


class UserRegistrationForm(forms.ModelForm):
    """
    Form for registering a new user with profile role selection and validation.
    """
    password = forms.CharField(
        widget=forms.PasswordInput,
        label="كلمة المرور"
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput,
        label="تأكيد كلمة المرور"
    )

    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES,
        initial='customer',
        label="نوع الحساب"
    )

    phone = forms.CharField(
        max_length=20,
        required=True,
        strip=True,
        label="رقم الهاتف",
        error_messages={
            'required': "رقم الهاتف مطلوب."
        }
    )

    location = forms.CharField(
        max_length=150,
        required=False,
        label="المحافظة / المنطقة"
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        labels = {
            'username': 'اسم المستخدم',
            'email': 'البريد الإلكتروني',
        }

    def clean_username(self):
        username = self.cleaned_data.get('username')

        if not re.match(r'^[\w.@+-]+$', username):
            raise ValidationError(
                "اسم المستخدم يجب أن يحتوي فقط على حروف إنجليزية، "
                "أرقام، والرموز المسموحة مثل @, ., +, -, _."
            )

        return username

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        # r'\+(970|972)[0-9]{9}', phone
        if not phone:
            raise ValidationError("رقم الهاتف مطلوب.")

        return phone

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error(
                'confirm_password',
                "كلمتا المرور غير متطابقتان."
            )

        return cleaned_data


class ProfileUpdateForm(forms.Form):
    """Validate editable account and profile details for the current user."""

    username = forms.CharField(
        max_length=150,
        label="اسم المستخدم",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "autocomplete": "username",
        }),
    )

    email = forms.EmailField(
        label="البريد الإلكتروني",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "autocomplete": "email",
        }),
    )

    phone = forms.CharField(
        max_length=20,
        required=True,
        strip=True,
        label="رقم الهاتف",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "type": "tel",
            "autocomplete": "tel",
        }),
        error_messages={"required": "رقم الهاتف مطلوب."},
    )

    location = forms.CharField(
        max_length=150,
        required=False,
        label="المحافظة / المنطقة",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "autocomplete": "address-level1",
        }),
    )

    def __init__(self, *args, user, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_username(self):
        username = self.cleaned_data["username"].strip()

        if not re.match(r"^[\w.@+-]+$", username):
            raise ValidationError(
                "اسم المستخدم يحتوي على رموز غير مسموحة."
            )

        if User.objects.filter(
            username__iexact=username
        ).exclude(pk=self.user.pk).exists():
            raise ValidationError("اسم المستخدم مستخدم بالفعل.")

        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip()

        if User.objects.filter(
            email__iexact=email
        ).exclude(pk=self.user.pk).exists():
            raise ValidationError(
                "البريد الإلكتروني مستخدم بالفعل."
            )

        return email

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "").strip()

        if not phone:
            raise ValidationError("رقم الهاتف مطلوب.")

        return phone
