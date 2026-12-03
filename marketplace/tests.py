from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from accounts.models import User
from vendor.models import Vendor
from menu.models import Category, FoodItem
from .models import CartItem, Order, VendorOrder

class MarketplaceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        def make_user(name,role):
            user=User.objects.create_user(name,'Example',name,f'{name}@example.com','Strong-pass!729')
            user.role=role; user.is_active=True; user.email_verified=True; user.save()
            return user
        cls.customer=make_user('customer',User.CUSTOMER)
        cls.other=make_user('other',User.CUSTOMER)
        cls.sellers=[]; cls.vendors=[]; cls.foods=[]; cls.categories=[]
        for n in ('first','second'):
            seller=make_user(n,User.VENDOR)
            vendor=Vendor.objects.create(user=seller,user_profile=seller.userprofile,vendor_name=n,vendor_license=f'vendor/license/{n}.png',is_approved=True)
            category=Category.objects.create(vendor=vendor,Category_name='Pizza')
            food=FoodItem.objects.create(vendor=vendor,category=category,food_title='Pizza',price=Decimal('12.50'),image='foodimages/pizza.png')
            cls.sellers.append(seller); cls.vendors.append(vendor); cls.foods.append(food); cls.categories.append(category)
    def checkout(self):
        self.client.force_login(self.customer)
        for food in self.foods: self.client.post(reverse('add_to_cart',args=[food.pk]))
        self.assertEqual(self.client.get(reverse('checkout')).status_code,200)
        data={'recipient':'Customer Example','phone':'1234567890','address':'Example street 1','checkout_key':self.client.session['checkout_key']}
        result=self.client.post(reverse('checkout'),data)
        self.assertEqual(result.status_code,302)
        return Order.objects.get(),data
    def test_public_pages_and_approval(self):
        self.assertEqual(self.client.get(reverse('home')).status_code,200)
        self.assertEqual(self.client.get(reverse('marketplace'),{'q':'Pizza'}).status_code,200)
        self.assertEqual(self.client.get(reverse('restaurant',args=[self.vendors[0].pk])).status_code,200)
        self.vendors[0].is_approved=False; self.vendors[0].save()
        self.assertEqual(self.client.get(reverse('restaurant',args=[self.vendors[0].pk])).status_code,404)
    def test_split_order_snapshot_and_retry(self):
        order,data=self.checkout()
        self.assertEqual(order.total,Decimal('25.00'))
        self.assertEqual(order.vendor_orders.count(),2)
        self.assertFalse(CartItem.objects.filter(user=self.customer).exists())
        self.assertRedirects(self.client.post(reverse('checkout'),data),reverse('order_detail',args=[order.pk]))
        self.foods[0].price=Decimal('40.00'); self.foods[0].save()
        self.assertEqual(order.vendor_orders.get(vendor=self.vendors[0]).items.get().unit_price,Decimal('12.50'))
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse('order_detail',args=[order.pk])).status_code,404)
    def test_cart_privacy_and_post(self):
        item=CartItem.objects.create(user=self.other,food=self.foods[0],quantity=1)
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get(reverse('add_to_cart',args=[self.foods[0].pk])).status_code,405)
        self.assertEqual(self.client.post(reverse('update_cart',args=[item.pk]),{'quantity':0}).status_code,404)
        csrf_client=Client(enforce_csrf_checks=True); csrf_client.force_login(self.customer)
        self.assertEqual(csrf_client.post(reverse('add_to_cart',args=[self.foods[0].pk])).status_code,403)
    def test_changed_price_rejected(self):
        self.client.force_login(self.customer)
        self.client.post(reverse('add_to_cart',args=[self.foods[0].pk])); self.client.get(reverse('checkout'))
        data={'recipient':'Customer Example','phone':'1234567890','address':'Example street 1','checkout_key':self.client.session['checkout_key']}
        self.foods[0].price=Decimal('15'); self.foods[0].save()
        self.assertRedirects(self.client.post(reverse('checkout'),data),reverse('cart'))
        self.assertFalse(Order.objects.exists())
    def test_vendor_isolation_and_transition(self):
        order,_=self.checkout(); sub=order.vendor_orders.get(vendor=self.vendors[0])
        self.client.force_login(self.sellers[1])
        self.assertEqual(self.client.post(reverse('update_order',args=[sub.pk]),{'status':'accepted'}).status_code,404)
        self.client.force_login(self.sellers[0])
        self.assertEqual(self.client.get(reverse('vendor_orders')).status_code,200)
        self.client.post(reverse('update_order',args=[sub.pk]),{'status':'delivered'})
        sub.refresh_from_db(); self.assertEqual(sub.status,'placed')
        self.client.post(reverse('update_order',args=[sub.pk]),{'status':'accepted'})
        sub.refresh_from_db(); self.assertEqual(sub.status,'accepted')
    def test_vendor_crud_isolation(self):
        self.client.force_login(self.sellers[0])
        for route in ('edit_category','fooditems_by_category'):
            self.assertEqual(self.client.get(reverse(route,args=[self.categories[1].pk])).status_code,404)
        self.assertEqual(self.client.post(reverse('delete_category',args=[self.categories[1].pk])).status_code,404)
        self.assertEqual(self.client.get(reverse('edit_food',args=[self.foods[1].pk])).status_code,404)
        self.assertEqual(self.client.get(reverse('delete_food',args=[self.foods[0].pk])).status_code,405)
        self.assertEqual(self.client.post(reverse('delete_food',args=[self.foods[1].pk])).status_code,404)
        self.assertEqual(self.client.get(reverse('menu_builder')).status_code,200)
        self.assertEqual(self.client.get(reverse('vendorDashboard')).status_code,200)
        self.assertEqual(self.client.get(reverse('vprofile')).status_code,200)
        response=self.client.post(reverse('edit_food',args=[self.foods[0].pk]),{'category':self.categories[1].pk,'food_title':'Pizza','price':'10','is_available':'on'})
        self.assertEqual(response.status_code,200)
        self.foods[0].refresh_from_db(); self.assertEqual(self.foods[0].category_id,self.categories[0].pk)
        self.assertEqual(self.foods[0].price, Decimal('12.50'))
    def test_license_not_public(self):
        self.assertEqual(self.client.get('/media/vendor/license/first.png').status_code,404)
        self.client.force_login(self.sellers[1])
        self.assertEqual(self.client.get(reverse('private_license',kwargs={'name':'vendor/license/first.png'})).status_code,404)

    def test_vendor_can_update_own_food(self):
        self.client.force_login(self.sellers[0])
        food = self.foods[0]
        response = self.client.post(reverse('edit_food', args=[food.pk]), {
            'category': self.categories[0].pk, 'food_title': 'Updated pizza',
            'price': '15.00', 'is_available': 'on',
        })
        self.assertRedirects(response, reverse('fooditems_by_category', args=[self.categories[0].pk]))
        food.refresh_from_db()
        self.assertEqual(food.food_title, 'Updated pizza')
        self.assertEqual(food.price, Decimal('15.00'))
