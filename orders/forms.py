from django import forms
from .models import Order

class OrderCheckoutForm(forms.ModelForm):
    """
    Form for customers to checkout, select pickup date, time, and location.
    """
    pickup_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="تاريخ الاستلام المقترح"
    )
    pickup_time = forms.TimeField(
        required=False,
        widget=forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
        label="ساعة الاستلام المقترحة"
    )
    pickup_location = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'أدخل نقطة الاستلام أو المدخل الرئيسي للمزرعة'}),
        label="نقطة الاستلام"
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'ملاحظات إضافية للمزارع (اختياري)'}),
        label="ملاحظات إضافية للمزارع"
    )

    class Meta:
        model = Order
        fields = ['pickup_date', 'pickup_time', 'pickup_location', 'notes']