from django.shortcuts import render, get_object_or_404, redirect
from django.http import FileResponse, Http404
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST
from django.db import transaction, IntegrityError
from .forms import VenderForm
from accounts.forms import UserProfileForm
from .models import Vendor
from accounts.models import UserProfile
from accounts.views import check_role_vendor
from menu.models import Category, FoodItem
from menu.forms import Form, FoodItemForm


def get_vendor(request): return get_object_or_404(Vendor, user=request.user)

@login_required
@user_passes_test(check_role_vendor)
def vprofile(request):
    vendor = get_vendor(request)
    profile = vendor.user_profile
    profile_form = UserProfileForm(request.POST if request.method == 'POST' else None, request.FILES or None, instance=profile)
    vendor_form = VenderForm(request.POST if request.method == 'POST' else None, request.FILES or None, instance=vendor)
    if request.method == 'POST':
        profile_valid, vendor_valid = profile_form.is_valid(), vendor_form.is_valid()
        if profile_valid and vendor_valid:
            with transaction.atomic():
                profile_form.save()
                if 'vendor_license' in vendor_form.changed_data or 'vendor_name' in vendor_form.changed_data:
                    vendor_form.instance.is_approved = False
                vendor_form.save()
            messages.success(request, 'Settings updated.')
            return redirect('vprofile')
    return render(request,'vendor/vprofile.html',locals())

@login_required
def private_license(request, name):
    qs = Vendor.objects.filter(vendor_license=name)
    if not (request.user.is_staff and request.user.is_admin): qs = qs.filter(user=request.user)
    vendor = get_object_or_404(qs)
    try:
        response = FileResponse(vendor.vendor_license.open('rb'), as_attachment=True)
    except FileNotFoundError: raise Http404
    response['Cache-Control'] = 'private, no-store'
    return response

@login_required
@user_passes_test(check_role_vendor)
def menu_builder(request):
    categories = Category.objects.filter(vendor=get_vendor(request)).order_by('create_at')
    return render(request,'vendor/menu_builder.html',{'categories':categories})

@login_required
@user_passes_test(check_role_vendor)
def fooditems_by_category(request, pk):
    vendor = get_vendor(request)
    category = get_object_or_404(Category, pk=pk, vendor=vendor)
    fooditems = FoodItem.objects.filter(vendor=vendor, category=category)
    return render(request,'vendor/fooditems_by_category.html',{'category':category,'fooditems':fooditems})


def _save(request, pk, model, form_class, template):
    vendor = get_vendor(request)
    instance = get_object_or_404(model,pk=pk,vendor=vendor) if pk is not None else None
    form = form_class(request.POST if request.method == 'POST' else None, request.FILES or None, instance=instance,vendor=vendor)
    if request.method == 'POST' and form.is_valid():
        try:
            with transaction.atomic(): obj = form.save()
        except IntegrityError: form.add_error(None,'Conflicting data. Please try another name.')
        else:
            messages.success(request,'Saved successfully.')
            return redirect('fooditems_by_category', obj.category_id) if model is FoodItem else redirect('menu_builder')
    return render(request, template, {'form':form,'category':instance if model is Category else None,'food':instance if model is FoodItem else None})

@login_required
@user_passes_test(check_role_vendor)
def add_category(request): return _save(request,None,Category,Form,'vendor/add_category.html')

@login_required
@user_passes_test(check_role_vendor)
def edit_category(request,pk): return _save(request,pk,Category,Form,'vendor/edit_category.html')

@login_required
@user_passes_test(check_role_vendor)
@require_POST
def delete_category(request,pk):
    get_object_or_404(Category,pk=pk,vendor=get_vendor(request)).delete()
    messages.success(request,'Category deleted.')
    return redirect('menu_builder')

@login_required
@user_passes_test(check_role_vendor)
def add_food(request): return _save(request,None,FoodItem,FoodItemForm,'vendor/add_food.html')

@login_required
@user_passes_test(check_role_vendor)
def edit_food(request,pk): return _save(request,pk,FoodItem,FoodItemForm,'vendor/edit_food.html')

@login_required
@user_passes_test(check_role_vendor)
@require_POST
def delete_food(request,pk):
    food = get_object_or_404(FoodItem,pk=pk,vendor=get_vendor(request))
    category_id = food.category_id
    food.delete()
    messages.success(request,'Food deleted.')
    return redirect('fooditems_by_category', category_id)
