# app/schemas/tool_outputs.py
from pydantic import BaseModel, Field, field_validator
from decimal import Decimal, ROUND_HALF_UP
from typing import Annotated

def to_decimal(v) -> Decimal:
    try:
        # Strip commas or currency symbols that might confuse the parser
        clean_v = str(v).replace(',', '').replace('$', '').strip()
        if not clean_v or clean_v == 'None':
            return Decimal("0.00")
        return Decimal(clean_v).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except:
        return Decimal("0.00")

class RevenueGrowthSchema(BaseModel):
    today_revenue: Decimal
    yesterday_revenue: Decimal
    growth_percentage: Decimal 

    @field_validator("today_revenue", "yesterday_revenue", "growth_percentage", mode="before")
    @classmethod # Fixed: field_validators must be classmethods
    def force_decimal_precision(cls, v):
        return to_decimal(v)

    @field_validator("growth_percentage")
    @classmethod
    def verify_math(cls, v, info):
        yesterday = info.data.get("yesterday_revenue")
        today = info.data.get("today_revenue")
        
        # If yesterday is zero, growth is 100% or 0%
        if not yesterday or yesterday == Decimal("0.00"):
            return v 
            
        expected = ((today - yesterday) / yesterday * Decimal("100")).quantize(Decimal("0.01"))
        # Use a small tolerance instead of exact match to avoid float-to-decimal noise
        if abs(v - expected) > Decimal("0.05"):
             raise ValueError(f"Math Error: Tool {v} != Expected {expected}")
        return v