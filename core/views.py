from django.shortcuts import render

def home_view(request):
    return render(request, 'base.html')

def about(request):
    return render(request, 'about.html')


def contact(request):
    return render(request, 'contact.html')