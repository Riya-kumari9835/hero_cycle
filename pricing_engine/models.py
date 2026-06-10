from django.db import models
from django.core.exceptions import ValidationError

class ComponentCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "Component Categories"

    def __str__(self):
        return self.name

class Component(models.Model):
    category = models.ForeignKey(ComponentCategory, on_delete=models.CASCADE, related_name='components')
    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return f"{self.name} ({self.sku})"

class ComponentPriceLog(models.Model):
    component = models.ForeignKey(Component, on_delete=models.CASCADE, related_name='price_logs')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)

    def clean(self):
        if self.price < 0:
            raise ValidationError({'price': 'Price cannot be negative.'})
        if self.effective_to and self.effective_from > self.effective_to:
            raise ValidationError({'effective_to': 'effective_from cannot be later than effective_to.'})

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        status = f"to {self.effective_to}" if self.effective_to else "onwards"
        return f"{self.component.name} - {self.price} ({self.effective_from} {status})"

class Quote(models.Model):
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    component_breakdown = models.JSONField(help_text="Immutable snapshot of component prices.")

    def clean(self):
        if self.total_price < 0:
            raise ValidationError({'total_price': 'Total price cannot be negative.'})

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Quote #{self.id} - {self.total_price} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"
