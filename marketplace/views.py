from collections import defaultdict
from decimal import Decimal
from uuid import uuid4
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import Q, Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from accounts.models import User
from accounts.views import check_role_customer, check_role_vendor
from menu.models import FoodItem, Category
from vendor.models import Vendor
from .models import CartItem, Order, VendorOrder, OrderItem
from .forms import CheckoutForm, QuantityForm


def restaurants(): return Vendor.objects.filter(is_approved=True,user__is_active=True).select_related('user_profile')

def available_food(): return FoodItem.objects.filter(is_available=True, vendor__is_approved=True, vendor__user__is_active=True)

def listings(request):
    query = request.GET.get('q','').strip()[:100]
    vendors = restaurants()
    if query:
        vendors = vendors.filter(Q(vendor_name__icontains=query)|Q(fooditem__food_title__icontains=query,fooditem__is_available=True)|Q(user_profile__city__icontains=query)).distinct()
    return render(request,'marketplace/listings.html',{'vendors':vendors.order_by('vendor_name'), 'query':query})

def restaurant(request,pk):
    restaurant = get_object_or_404(restaurants(),pk=pk)
    categories = Category.objects.filter(vendor=restaurant).prefetch_related(Prefetch('fooditem_set',queryset=available_food().filter(vendor=restaurant),to_attr='available_items'))
    return render(request,'marketplace/restaurant.html',{'restaurant':restaurant,'categories':categories})


def _cart(user): return CartItem.objects.filter(user=user).select_related('food','food__vendor','food__vendor__user').order_by('pk')

def _available(item): return item.food.is_available and item.food.vendor.is_approved and item.food.vendor.user.is_active

def _total(items): return sum((item.subtotal for item in items),Decimal('0.00'))

def _lock_user(user): User.objects.select_for_update().get(pk=user.pk)

@login_required
@user_passes_test(check_role_customer)
def cart(request):
    items = list(_cart(request.user))
    return render(request,'marketplace/cart.html',{'items':items,'total':_total(items),'unavailable':any(not _available(i) for i in items)})

@login_required
@user_passes_test(check_role_customer)
@require_POST
@transaction.atomic
def add_to_cart(request,pk):
    _lock_user(request.user)
    food = get_object_or_404(available_food(),pk=pk)
    if not CartItem.objects.filter(user=request.user,food=food).exists() and CartItem.objects.filter(user=request.user).count() >= 50:
        messages.error(request,'Your cart can contain at most 50 distinct items.')
        return redirect('cart')
    item, created = CartItem.objects.get_or_create(user=request.user,food=food,defaults={'quantity':1})
    if not created:
        item.quantity = min(99,item.quantity+1)
        item.save(update_fields=['quantity'])
    messages.success(request,'Item added to cart.')
    return redirect('cart')

@login_required
@user_passes_test(check_role_customer)
@require_POST
@transaction.atomic
def update_cart(request,pk):
    _lock_user(request.user)
    item = get_object_or_404(CartItem,pk=pk,user=request.user)
    form = QuantityForm(request.POST)
    if form.is_valid():
        quantity = form.cleaned_data['quantity']
        if not quantity: item.delete()
        elif _available(item):
            item.quantity = quantity
            item.save(update_fields=['quantity'])
        else: messages.error(request,'Remove unavailable items before checkout.')
    else: messages.error(request,'Quantity must be between 0 and 99.')
    return redirect('cart')

@login_required
@user_passes_test(check_role_customer)
def checkout(request):
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            with transaction.atomic():
                _lock_user(request.user)
                existing = Order.objects.filter(customer=request.user,checkout_key=data['checkout_key']).first()
                if existing: return redirect('order_detail',pk=existing.pk)
                if str(data['checkout_key']) != request.session.get('checkout_key'):
                    messages.error(request,'Checkout expired. Please try again.')
                    return redirect('cart')
                items = list(_cart(request.user))
                # Lock current menu rows and vendor rows before taking price snapshots.
                foods = {f.pk:f for f in FoodItem.objects.select_for_update().filter(pk__in=[i.food_id for i in items]).order_by('pk')}
                vendors = {v.pk:v for v in Vendor.objects.select_for_update().filter(pk__in=[f.vendor_id for f in foods.values()]).order_by('pk')}
                if not items or any(i.food_id not in foods or not foods[i.food_id].is_available or not vendors[foods[i.food_id].vendor_id].is_approved or not vendors[foods[i.food_id].vendor_id].user.is_active for i in items):
                    messages.error(request,'Cart is empty or contains unavailable food.')
                    return redirect('cart')
                groups = defaultdict(list)
                for item in items:
                    item.food = foods[item.food_id]
                    groups[item.food.vendor_id].append(item)
                total = _total(items)
                # Do not silently place a changed basket at a different total.
                snapshot = [[i.food_id,i.quantity,str(i.food.price)] for i in items]
                if snapshot != request.session.get('checkout_snapshot') or settings.CURRENCY_CODE != request.session.get('checkout_currency'):
                    messages.error(request,'Your cart or prices changed. Review the cart and try again.')
                    return redirect('cart')
                order = Order.objects.create(customer=request.user,recipient=data['recipient'],phone=data['phone'],address=data['address'],checkout_key=data['checkout_key'],currency=settings.CURRENCY_CODE,total=total)
                for vendor_id, lines in groups.items():
                    sub = VendorOrder.objects.create(order=order,vendor_id=vendor_id,vendor_name=vendors[vendor_id].vendor_name,total=_total(lines))
                    OrderItem.objects.bulk_create([OrderItem(vendor_order=sub,food=i.food,title=i.food.food_title,unit_price=i.food.price,quantity=i.quantity) for i in lines])
                CartItem.objects.filter(user=request.user).delete()
            request.session.pop('checkout_key',None)
            request.session.pop('checkout_snapshot',None)
            request.session.pop('checkout_currency',None)
            messages.success(request,'Order placed. Payment is cash on delivery.')
            return redirect('order_detail',pk=order.pk)
    else:
        items = list(_cart(request.user))
        if not items or any(not _available(i) for i in items): return redirect('cart')
        key = uuid4()
        request.session['checkout_key'] = str(key)
        request.session['checkout_currency'] = settings.CURRENCY_CODE
        request.session['checkout_snapshot'] = [[i.food_id,i.quantity,str(i.food.price)] for i in items]
        profile = getattr(request.user,'userprofile',None)
        form = CheckoutForm(initial={'checkout_key':key,'recipient':f'{request.user.first_name} {request.user.last_name}'.strip(),'phone':request.user.phone_number,'address':getattr(profile,'address','')})
    items = list(_cart(request.user))
    return render(request,'marketplace/checkout.html',{'form':form,'items':items,'total':_total(items)})

@login_required
@user_passes_test(check_role_customer)
def customer_orders(request):
    return render(request,'marketplace/orders.html',{'orders':request.user.orders.prefetch_related('vendor_orders')})

@login_required
@user_passes_test(check_role_customer)
def order_detail(request,pk):
    order = get_object_or_404(Order.objects.prefetch_related('vendor_orders__items'),pk=pk,customer=request.user)
    return render(request,'marketplace/order_detail.html',{'order':order})

@login_required
@user_passes_test(check_role_vendor)
def vendor_orders(request):
    orders = VendorOrder.objects.filter(vendor__user=request.user).select_related('order').prefetch_related('items')
    return render(request,'marketplace/vendor_orders.html',{'orders':orders})

@login_required
@user_passes_test(check_role_vendor)
@require_POST
@transaction.atomic
def update_order(request,pk):
    order = get_object_or_404(VendorOrder.objects.select_for_update(),pk=pk,vendor__user=request.user)
    status = request.POST.get('status')
    if status in dict(order.next_statuses):
        order.status = status
        order.save(update_fields=['status','updated_at'])
        messages.success(request,'Order status updated.')
    else: messages.error(request,'Invalid status transition.')
    return redirect('vendor_orders')
