from django.db import models
from users.models import CustomUser 
from finance.models import Account



class Category(models.Model):
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=10, choices=(('kirim', 'Kirim'), ('chiqim', 'Chiqim')))

    def __str__(self):
        return self.name


class Transaction(models.Model):
    TYPE_CHOICES = (
        ('kirim', 'Kirim'),
        ('chiqim', 'Chiqim'),
    )

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.type} - {self.amount}"


