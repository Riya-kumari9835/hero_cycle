from django.core.management.base import BaseCommand
from datetime import date
from pricing_engine.models import ComponentCategory, Component, ComponentPriceLog

class Command(BaseCommand):
    help = 'Seeds the database with dummy pricing data for testing variance.'

    def handle(self, *args, **kwargs):
        ComponentPriceLog.objects.all().delete()
        Component.objects.all().delete()
        ComponentCategory.objects.all().delete()

        cat_tyre = ComponentCategory.objects.create(name='Tyre')
        cat_frame = ComponentCategory.objects.create(name='Frame')
        cat_gear = ComponentCategory.objects.create(name='Gear')

        tyre_1 = Component.objects.create(category=cat_tyre, name='All-Terrain Tyre', sku='TYR-AT-01')
        frame_1 = Component.objects.create(category=cat_frame, name='Carbon Fiber Frame', sku='FRM-CF-02')
        gear_1 = Component.objects.create(category=cat_gear, name='7-Speed Derailleur', sku='GER-7S-03')

        # Tyre prices: January vs December variance
        ComponentPriceLog.objects.create(
            component=tyre_1,
            price=200.00,
            effective_from=date(2023, 1, 1),
            effective_to=date(2023, 11, 30)
        )
        ComponentPriceLog.objects.create(
            component=tyre_1,
            price=230.00,
            effective_from=date(2023, 12, 1),
            effective_to=None
        )

        # Frame prices: January vs December variance
        ComponentPriceLog.objects.create(
            component=frame_1,
            price=4500.00,
            effective_from=date(2023, 1, 1),
            effective_to=date(2023, 11, 30)
        )
        ComponentPriceLog.objects.create(
            component=frame_1,
            price=4800.00,
            effective_from=date(2023, 12, 1),
            effective_to=None
        )

        # Gear prices: Static throughout the year
        ComponentPriceLog.objects.create(
            component=gear_1,
            price=850.00,
            effective_from=date(2023, 1, 1),
            effective_to=None
        )

        self.stdout.write(self.style.SUCCESS('Successfully seeded database with variant pricing data.'))
