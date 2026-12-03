from django.shortcuts import render
from marketplace.views import restaurants

def home(request):
    return render(request,'home.html',{'featured':restaurants().order_by('-created_at')[:6]})
