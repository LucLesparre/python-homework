def fib1(n):
    if n==1:
        return 1
    elif n==2:
        return 2
    else:
        return fib1(n-1) + fib1(n-2)

def mon_cache(func):
    d= {}
    def wrapper(*params, **attributs):
        

        if params not in d:
            result = func(*params, **attributs)
            d[*params]= result

        return d[*params]

    return wrapper


@mon_cache
def fib2(n):
    if n==1:
        return 1
    elif n==2:
        return 2
    else:
        return fib2(n-1) + fib2(n-2)
