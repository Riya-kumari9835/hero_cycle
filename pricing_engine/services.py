from datetime import date
from typing import List, Dict, Any, Optional
from django.db.models import Q
from django.utils import timezone
from pricing_engine.models import Component, ComponentPriceLog

class PriceNotFoundError(Exception):
    """Raised when a component lacks a defined price for a specific date."""
    pass

class PricingService:
    @staticmethod
    def calculate_cycle_price(component_ids: List[int], target_date: Optional[date] = None) -> Dict[str, Any]:
        if target_date is None:
            target_date = timezone.now().date()
            
        components = Component.objects.filter(id__in=component_ids)
        
        if len(components) != len(set(component_ids)):
            found_ids = set(components.values_list('id', flat=True))
            missing_ids = set(component_ids) - found_ids
            raise ValueError(f"Components not found for IDs: {list(missing_ids)}")

        breakdown = []
        total_price = 0.0

        for component in components:
            price_log = ComponentPriceLog.objects.filter(
                component=component,
                effective_from__lte=target_date
            ).filter(
                Q(effective_to__gte=target_date) | Q(effective_to__isnull=True)
            ).first()

            if not price_log:
                raise PriceNotFoundError(f"No active price found for component '{component.name}' (SKU: {component.sku}) on date {target_date}.")

            price_value = float(price_log.price)
            total_price += price_value
            
            breakdown.append({
                'component_id': component.id,
                'name': component.name,
                'category': component.category.name,
                'sku': component.sku,
                'price': price_value
            })

        return {
            'target_date': target_date.isoformat(),
            'total_price': round(total_price, 2),
            'breakdown': breakdown
        }
