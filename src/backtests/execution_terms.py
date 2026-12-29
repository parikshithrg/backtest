"""Effective-dated synthetic charge and explicit cash-release adapters.

These adapters do not authenticate historical rules or admit historical trading.
"""
from dataclasses import dataclass
from datetime import date
from decimal import (Decimal,Context,localcontext,ROUND_HALF_UP,ROUND_HALF_EVEN,
                     ROUND_CEILING,ROUND_FLOOR,InvalidOperation,DivisionByZero,Overflow)
from .execution import whole


def day(s):
    d=date.fromisoformat(s)
    if d.isoformat()!=s:raise ValueError('Canonical ISO date required')
    return s

def decimal(s):
    d=Decimal(str(s))
    if not d.is_finite():raise ValueError('Finite decimal required')
    return d

def context():
    return Context(prec=60,rounding=ROUND_HALF_EVEN,Emin=-999999,Emax=999999,
                   flags=[],traps=[InvalidOperation,DivisionByZero,Overflow])

@dataclass(frozen=True)
class Charge:
    name:str
    basis:str
    rate:Decimal
    sides:tuple=('buy','sell')
    dependencies:tuple=()
    cap:Decimal|None=None
    quantum:Decimal=Decimal('.01')
    rounding:str=ROUND_HALF_UP
    def __post_init__(self):
        object.__setattr__(self,'rate',decimal(self.rate));object.__setattr__(self,'quantum',decimal(self.quantum))
        object.__setattr__(self,'sides',tuple(self.sides));object.__setattr__(self,'dependencies',tuple(self.dependencies))
        if self.cap is not None:object.__setattr__(self,'cap',decimal(self.cap))
        if not self.name or self.basis not in ('TURNOVER','PER_FILL','PRIOR_COMPONENTS') or self.rate<0 or self.quantum<=0:
            raise ValueError('Explicit valid charge basis/rate/quantum required')
        if self.cap is not None and self.cap<0:raise ValueError('Negative charge cap')
        if not self.sides or set(self.sides)-{'buy','sell'} or len(set(self.sides))!=len(self.sides):raise ValueError('Explicit charge sides required')
        if self.rounding not in (ROUND_HALF_UP,ROUND_HALF_EVEN,ROUND_CEILING,ROUND_FLOOR):raise ValueError('Explicit rounding required')
        if (self.basis=='PRIOR_COMPONENTS')!=bool(self.dependencies) or len(set(self.dependencies))!=len(self.dependencies):raise ValueError('Explicit unique component dependencies required')
        # quantize represents decimal places, not rounding to arbitrary tick multiples.
        with localcontext(context()):canonical=self.quantum.normalize()
        if canonical.as_tuple().digits!=(1,):raise ValueError('Currency quantum must be a power of ten')
        object.__setattr__(self,'quantum',canonical)

@dataclass(frozen=True)
class CostPeriod:
    id:str
    valid_from:str
    valid_through:str
    charges:tuple
    def __post_init__(self):
        day(self.valid_from);day(self.valid_through)
        object.__setattr__(self,'charges',tuple(self.charges))
        if not self.id or self.valid_from>self.valid_through:raise ValueError('Valid effective charge interval required')
        seen=set()
        for c in self.charges:
            if not isinstance(c,Charge) or c.name in seen or set(c.dependencies)-seen:raise ValueError('Unique prior ordered charge dependencies required')
            seen.add(c.name)
        if not seen:raise ValueError('Explicit components required, even for zero charge scenarios')

@dataclass(frozen=True)
class FeeQuote:
    schedule_id:str
    total:Decimal
    components:tuple

@dataclass(frozen=True)
class DatedFeeSchedule:
    periods:tuple
    kind:str='synthetic'
    def __post_init__(self):
        if self.kind!='synthetic':raise ValueError('Historical cost authentication/admission unavailable')
        object.__setattr__(self,'periods',tuple(self.periods))
        if not self.periods or any(not isinstance(p,CostPeriod) for p in self.periods):raise ValueError('Explicit cost periods required')
        ordered=sorted(self.periods,key=lambda p:p.valid_from)
        if len({p.id for p in ordered})!=len(ordered) or any(a.valid_through>=b.valid_from for a,b in zip(ordered,ordered[1:])):raise ValueError('Overlapping/duplicate cost periods')
    def quote(self,session,side,quantity,price):
        day(session);whole(quantity,positive=True);price=decimal(price)
        if side not in ('buy','sell') or price<=0:raise ValueError('Valid fill side/price required')
        matched=[p for p in self.periods if p.valid_from<=session<=p.valid_through]
        if len(matched)!=1:raise ValueError('No unique dated charge schedule for fill')
        p=matched[0];values={}
        with localcontext(context()):
            for c in p.charges:
                base=price*quantity if c.basis=='TURNOVER' else Decimal(1) if c.basis=='PER_FILL' else sum((values[k] for k in c.dependencies),Decimal(0))
                value=base*c.rate if side in c.sides else Decimal(0)
                if c.cap is not None:value=min(value,c.cap)
                values[c.name]=value.quantize(c.quantum,rounding=c.rounding)
            return FeeQuote(p.id,sum(values.values(),Decimal(0)),tuple(values.items()))

@dataclass(frozen=True)
class ExplicitSaleRelease:
    releases:tuple
    kind:str='synthetic'
    def __post_init__(self):
        if self.kind!='synthetic':raise ValueError('Historical settlement authentication/admission unavailable')
        object.__setattr__(self,'releases',tuple(tuple(r) for r in self.releases))
        seen=set()
        for sale,release in self.releases:
            day(sale);day(release)
            if sale in seen or release<sale:raise ValueError('Duplicate/backdated sale release')
            seen.add(sale)
    def release_for(self,session):
        day(session)
        matched=[r for s,r in self.releases if s==session]
        if len(matched)!=1:raise ValueError('Explicit sale release date missing')
        return matched[0]
