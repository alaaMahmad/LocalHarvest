from django import forms
from .models import Opportunity

class OpportunityForm(forms.ModelForm):
    class Meta:
        model = Opportunity
        fields = [
            'title',
            'description',
            'opportunity_type',
            'date',
            'start_time',
            'duration_hours',
            'reward_amount',
            'capacity',
            'governorate',
            'area',
        ]
        labels = {
            'title': 'عنوان الفرصة',
            'description': 'وصف المهمة',
            'opportunity_type': 'نوع الفرصة',
            'date': 'تاريخ التنفيذ',
            'start_time': 'وقت البدء',
            'duration_hours': 'مدة العمل (بالساعات)',
            'reward_amount': 'مبلغ المكافأة الرمزية (إن وجدت)',
            'capacity': 'السعة الاستيعابية (عدد المقاعد)',
            'governorate': 'المحافظة',
            'area': 'المنطقة',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'description': forms.Textarea(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2', 'rows': 3}),
            'opportunity_type': forms.Select(attrs={'class': 'form-select lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'start_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'duration_hours': forms.NumberInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2', 'min': '1'}),
            'reward_amount': forms.NumberInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2', 'min': '0', 'step': '0.01'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2', 'min': '1'}),
            'governorate': forms.TextInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'area': forms.TextInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
        }