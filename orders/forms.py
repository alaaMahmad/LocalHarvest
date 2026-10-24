
from django import forms
from django.utils import timezone
from .models import Order


class OrderCheckoutForm(forms.ModelForm):
    """
    Form for customers to select pickup date, time, and location.
    """

    pickup_date = forms.DateField(
        widget=forms.DateInput(
            attrs={'type': 'date', 'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}
        ),
        label="تاريخ الاستلام المقترح"
    )

    pickup_time = forms.TimeField(
        required=False,
        widget=forms.TimeInput(
            attrs={'type': 'time', 'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}
        ),
        label="ساعة الاستلام المقترحة"
    )

    pickup_location = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2',
            'placeholder': 'أدخل نقطة الاستلام أو المدخل الرئيسي للمزرعة'
        }),
        label="نقطة الاستلام"
    )

    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2',
            'rows': 3,
            'placeholder': 'ملاحظات إضافية للمزارع (اختياري)'
        }),
        label="ملاحظات إضافية للمزارع"
    )

    class Meta:
        model = Order
        fields = [
            'pickup_date',
            'pickup_time',
            'pickup_location',
            'notes'
        ]

    def clean_pickup_date(self):
        pickup_date = self.cleaned_data['pickup_date']

        if pickup_date < timezone.localdate():
            raise forms.ValidationError(
                "لا يمكن اختيار تاريخ استلام في الماضي."
            )

        return pickup_date



