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
            'image',
        ]

        labels = {
            'name': 'اسم المحصول',
            'category': 'التصنيف',
            'description': 'وصف المحصول',
            'price': 'السعر بالشيكل',
            'unit': 'الوحدة',
            'available_quantity': 'الكمية المتاحة',
            'season': 'الموسم',
            'image': 'صورة المحصول',
        }

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'category': forms.TextInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'description': forms.Textarea(
                attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2', 'rows': 3}
            ),
            'price': forms.NumberInput(
                attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2', 'min': '0', 'step': '0.01'}
            ),
            'unit': forms.TextInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'available_quantity': forms.NumberInput(
                attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2', 'min': '0'}
            ),
            'season': forms.TextInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'image': forms.ClearableFileInput(
                attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2', 'accept': 'image/*'}
            ),
        }

    def clean_price(self):
        price = self.cleaned_data['price']

        if price < 0:
            raise forms.ValidationError(
                'السعر لا يمكن أن يكون سالبًا.'
            )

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
            'image',
        ]

        labels = {
            'name': 'اسم المزرعة',
            'description': 'وصف المزرعة',
            'governorate': 'المحافظة',
            'area': 'المنطقة',
            'address': 'العنوان',
            'image': 'صورة المزرعة',
        }

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'description': forms.Textarea(
                attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2', 'rows': 3}
            ),
            'governorate': forms.TextInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'area': forms.TextInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'address': forms.TextInput(attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2'}),
            'image': forms.ClearableFileInput(
                attrs={'class': 'form-control lh-surface lh-radius-10px lh-text-text lh-bg-white lh-border-color-green-2', 'accept': 'image/*'}
            ),
        }