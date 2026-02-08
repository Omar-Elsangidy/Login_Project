from django.db import models

# Create your models here.

class account(models.Model):
    Username = models.CharField(max_length= 20)
    Email = models.CharField(max_length=64)
    Password = models.CharField(max_length=32)
    status = models.CharField(max_length=12)

    def __str__(self):
        return (f"username: {self.Username}, Email: {self.Email}, Password: {self.Password[:4]}****, this account has {self.status} role.")
    

class AnalyticsReport(models.Model):
    Date = models.DateField(primary_key=True)
    A = models.IntegerField(default=0)
    B = models.IntegerField(default=0)
    C = models.IntegerField(default=0)
    D = models.IntegerField(default=0)
    E = models.IntegerField(default=0)
    F = models.IntegerField(default=0)
    G = models.IntegerField(default=0)
    H = models.IntegerField(default=0)
    I = models.IntegerField(default=0)
    J = models.IntegerField(default=0)
    K = models.IntegerField(default=0)
    L = models.IntegerField(default=0)
    M = models.IntegerField(default=0)
    N = models.IntegerField(default=0)
    O = models.IntegerField(default=0)
    P = models.IntegerField(default=0)
    R = models.IntegerField(default=0)
    S = models.IntegerField(default=0)
    T = models.IntegerField(default=0)

    class Meta:
        db_table = 'AnalyticsReport'

    def __str__(self):
        return f"AnalyticsReport on {self.Date}"
