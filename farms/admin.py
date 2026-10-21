from django.contrib import admin
from .models import Farm, Produce

@admin.register(Farm)
class FarmAdmin(admin.ModelAdmin):
    list_display = ('name', 'farmer', 'governorate', 'is_approved', 'created_at')
    list_filter = ('governorate', 'is_approved')
    search_fields = ('name', 'farmer__username', 'governorate')

@admin.register(Produce)
class ProduceAdmin(admin.ModelAdmin):
    list_display = ('name', 'farm', 'price', 'unit', 'available_quantity', 'is_active', 'created_at')
    list_filter = ('is_active', 'category', 'season')
    search_fields = ('name', 'farm__name', 'category')