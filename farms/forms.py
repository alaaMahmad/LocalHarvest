from django import forms
from .models import Produce, Farm

class ProduceForm(forms.ModelForm):
    class Meta:
        model = Produce
        fields = [
            'name',
            'category',
            'description',
            'price',
            'unit',
            'available_quantity',
            'season',
        ]
        labels = {
            'name': 'اسم المحصول',
            'category': 'التصنيف',
            'description': 'وصف المحصول',
            'price': 'السعر بالشيكل',
            'unit': 'الوحدة',
            'available_quantity': 'الكمية المتاحة',
            'season': 'الموسم',
        }

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3}
            ),
            'price': forms.NumberInput(
                attrs={'class': 'form-control', 'min': '0', 'step': '0.01'}
            ),
            'unit': forms.TextInput(attrs={'class': 'form-control'}),
            'available_quantity': forms.NumberInput(
                attrs={'class': 'form-control', 'min': '0'}
            ),
            'season': forms.TextInput(attrs={'class': 'form-control'}),
        }
    def clean_price(self):
        price = self.cleaned_data['price']

        if price < 0:
            raise forms.ValidationError('السعر لا يمكن أن يكون سالبًا.')

        return price

class FarmForm(forms.ModelForm):
    class Meta:
        model = Farm
        fields = [
            'name',
            'description',
            'governorate',
            'area',
            'address',
        ]
        labels = {
            'name': 'اسم المزرعة',
            'description': 'وصف المزرعة',
            'governorate': 'المحافظة',
            'area': 'المنطقة',
            'address': 'العنوان',
        }

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3}
            ),
            'governorate': forms.TextInput(attrs={'class': 'form-control'}),
            'area': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.TextInput(attrs={'class': 'form-control'}),
        }