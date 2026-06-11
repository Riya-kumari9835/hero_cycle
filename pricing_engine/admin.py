from django.contrib import admin
from .models import Component , ComponentCategory , ComponentPriceLog

# Register your models here.

admin.site.register(ComponentCategory)
admin.site.register(Component)
admin.site.register(ComponentPriceLog)