"""PM2.5-only US EPA NowCast sub-index. See docs/aqi-method.md."""
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
import math

BANDS = [(0,9,0,50,'Good','#16824b'), (9.1,35.4,51,100,'Moderate','#b48900'),
         (35.5,55.4,101,150,'Unhealthy for sensitive groups','#d86619'),
         (55.5,125.4,151,200,'Unhealthy','#ce3548'),
         (125.5,225.4,201,300,'Very unhealthy','#8547a4'),
         (225.5,325.4,301,500,'Hazardous','#802338')]

def pm25_index(value):
    if not math.isfinite(value) or value < 0:
        raise ValueError('PM2.5 must be finite and nonnegative')
    c = Decimal(str(value)).quantize(Decimal('0.1'), rounding=ROUND_DOWN)
    for lo,hi,ilo,ihi,label,color in BANDS:
        if c <= Decimal(str(hi)) or hi == 325.4:
            a,b = Decimal(str(lo)),Decimal(str(hi))
            index = Decimal(ilo) + (c-a)*(ihi-ilo)/(b-a)
            return {'aqi':int(index.quantize(Decimal('1'),rounding=ROUND_HALF_UP)),
                    'category':label, 'color':color}

def nowcast(values):
    """Up to 12 hourly values, newest first. Missing hours MUST remain None."""
    values = values[:12]
    if sum(v is not None for v in values[:3]) < 2:
        return None
    valid = [v for v in values if v is not None]
    if any(not math.isfinite(v) or v < 0 for v in valid):
        raise ValueError('Invalid hourly concentration')
    weight = max(0.5, min(valid)/max(valid)) if max(valid) else 1.0
    return sum(v*weight**i for i,v in enumerate(values) if v is not None)/sum(weight**i for i,v in enumerate(values) if v is not None)
