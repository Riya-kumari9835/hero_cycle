import json
from datetime import datetime
from django.http import JsonResponse
from django.shortcuts import render
from django.views import View
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from pricing_engine.services import PricingService, PriceNotFoundError
from pricing_engine.models import Component

def dashboard_view(request):
    frames = Component.objects.filter(category__name='Frame')
    gears = Component.objects.filter(category__name='Gear')
    tyres = Component.objects.filter(category__name='Tyre')
    return render(request, 'pricing/dashboard.html', {'frames': frames, 'gears': gears, 'tyres': tyres})

@method_decorator(csrf_exempt, name='dispatch')
class PricingCalculateView(View):
    def post(self, request, *args, **kwargs) -> JsonResponse:
        try:
            body = json.loads(request.body)
            component_ids = body.get('component_ids')
            date_str = body.get('target_date')
            
            if not component_ids or not isinstance(component_ids, list):
                return JsonResponse(
                    {'error': 'A valid list of component_ids is required.'}, 
                    status=400
                )
            
            target_date = None
            if date_str:
                try:
                    target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                except ValueError:
                    return JsonResponse(
                        {'error': 'Invalid date format. Please use YYYY-MM-DD.'}, 
                        status=400
                    )
            
            result = PricingService.calculate_cycle_price(
                component_ids=component_ids, 
                target_date=target_date
            )
            
            return JsonResponse(result, status=200)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Malformed JSON body.'}, status=400)
        except PriceNotFoundError as e:
            return JsonResponse({'error': str(e)}, status=404)
        except ValueError as e:
            return JsonResponse({'error': str(e)}, status=400)
        except Exception as e:
            return JsonResponse({'error': 'An unexpected server error occurred.'}, status=500)
