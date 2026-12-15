import datetime

def p(o, c, s):
    t = 0
    for i in o.items:
        if i.qty > 0:
            if i.price > 100:
                t = t + i.price * i.qty * 0.9
            else:
                t = t + i.price * i.qty
    if c == 'VIP':
        t = t * 0.85
    elif c == 'GOLD':
        t = t * 0.92
    elif c == 'SILVER':
        t = t * 0.97
    if s == 'express':
        t = t + 250
    elif s == 'standard':
        t = t + 100
    elif s == 'economy':
        t = t + 50
    if t > 10000:
        if c == 'VIP':
            t = t - 500
        elif c == 'GOLD':
            t = t - 300
        else:
            t = t - 100
    if t < 0:
        t = 0
    return t

def p2(o, c, s):
    t = 0
    for i in o.items:
        if i.qty > 0:
            if i.price > 100:
                t = t + i.price * i.qty * 0.9
            else:
                t = t + i.price * i.qty
    if c == 'VIP':
        t = t * 0.85
    elif c == 'GOLD':
        t = t * 0.92
    elif c == 'SILVER':
        t = t * 0.97
    if s == 'express':
        t = t + 250
    elif s == 'standard':
        t = t + 100
    elif s == 'economy':
        t = t + 50
    if t > 10000:
        if c == 'VIP':
            t = t - 500
        elif c == 'GOLD':
            t = t - 300
        else:
            t = t - 100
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
