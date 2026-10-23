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
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'opportunity_type': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'start_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'duration_hours': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'reward_amount': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '0.01'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'governorate': forms.TextInput(attrs={'class': 'form-control'}),
            'area': forms.TextInput(attrs={'class': 'form-control'}),
        }