from vendor.models import Vendor

def get_vendor(request):
    return {'vendor': Vendor.objects.filter(user=request.user).select_related('user_profile').first() if request.user.is_authenticated else None}
