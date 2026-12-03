from hashlib import sha256
from django.core.cache import cache
from django.http import HttpResponse
from functools import wraps


def throttle(scope, limit, seconds=900):
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if request.method == 'POST':
                ip = request.META.get('REMOTE_ADDR','unknown')
                key = 'foodonline:' + scope + ':' + sha256(ip.encode()).hexdigest()
                if cache.add(key,1,seconds): count=1
                else:
                    try: count=cache.incr(key)
                    except ValueError:
                        cache.add(key,1,seconds); count=1
                if count > limit:
                    return HttpResponse('Too many requests. Try again later.',status=429,headers={'Retry-After':str(seconds)})
            return view(request,*args,**kwargs)
        return wrapper
    return decorator
