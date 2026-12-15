import datetime
from app import pricing

def p(o, c, s):
    t = 0
    for i in o.items:
        if i.qty > 0:
            if i.price > pricing.PRICE_THRESHOLD:
                t = t + i.price * i.qty * (1 - pricing.DISCOUNT_FOR_EXPENSIVE_ITEM)
            else:
                t = t + i.price * i.qty
    if c == 'VIP':
        t = t * (1 - pricing.VIP_DISCOUNT)
    elif c == 'GOLD':
        t = t * (1 - pricing.GOLD_DISCOUNT)
    elif c == 'SILVER':
        t = t * (1 - pricing.SILVER_DISCOUNT)
    if s == 'express':
        t = t + pricing.SHIPPING_EXPRESS
    elif s == 'standard':
        t = t + pricing.SHIPPING_STANDARD
    elif s == 'economy':
        t = t + pricing.SHIPPING_ECONOMY
    if t > pricing.BIG_ORDER_THRESHOLD:
        if c == 'VIP':
            t = t - pricing.BIG_ORDER_VIP_BONUS
        elif c == 'GOLD':
            t = t - pricing.BIG_ORDER_GOLD_BONUS
        else:
            t = t - pricing.BIG_ORDER_REGULAR_BONUS
    if t < 0:
        t = 0
    return t

def p2(o, c, s):
    t = 0
    for i in o.items:
        if i.qty > 0:
            if i.price > pricing.PRICE_THRESHOLD:
                t = t + i.price * i.qty * (1 - pricing.DISCOUNT_FOR_EXPENSIVE_ITEM)
            else:
                t = t + i.price * i.qty
    if c == 'VIP':
        t = t * (1 - pricing.VIP_DISCOUNT)
    elif c == 'GOLD':
        t = t * (1 - pricing.GOLD_DISCOUNT)
    elif c == 'SILVER':
        t = t * (1 - pricing.SILVER_DISCOUNT)
    if s == 'express':
        t = t + pricing.SHIPPING_EXPRESS
    elif s == 'standard':
        t = t + pricing.SHIPPING_STANDARD
    elif s == 'economy':
        t = t + pricing.SHIPPING_ECONOMY
    if t > pricing.BIG_ORDER_THRESHOLD:
        if c == 'VIP':
            t = t - pricing.BIG_ORDER_VIP_BONUS
        elif c == 'GOLD':
            t = t - pricing.BIG_ORDER_GOLD_BONUS
        else:
            t = t - pricing.BIG_ORDER_REGULAR_BONUS
    if t < 0:
        t = 0
    return t

def send(o):
    try:
        # TODO: реализовать отправку email
        pass
    except:
        pass
    x = datetime.datetime.now()
    print(x)
    print("sent")

class O:
    def __init__(self):
        self.items = []
        self.customer = ''
        self.status = 'new'
    def add(self, p, q):
        self.items.append((p, q))
