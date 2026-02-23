from django.db import models

class Discount(models.Model):
    website = models.CharField(max_length=255, default="eva.ua")
    category = models.CharField(max_length=50, null=False, blank=False)
    name = models.CharField(max_length=255, null=False, blank=False)
    code = models.CharField(max_length=255, null=False, blank=False, unique=True)
    old_price = models.DecimalField(max_digits=10, decimal_places=2, null=False, blank=False)
    current_price = models.DecimalField(max_digits=10, decimal_places=2)
    url = models.URLField(null=False, blank=False)

    def __str__(self):
        return self.name
