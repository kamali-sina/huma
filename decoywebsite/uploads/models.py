from django.db import models


# Create your models here.
class Review(models.Model):
    ip = models.CharField(max_length=30, null=False, default="0.0.0.0")
    content = models.CharField(max_length=500, null=True)

    def __str__(self):
        return str(self.id)


class Payloads(models.Model):
    id = models.AutoField(primary_key=True)
    destination = models.CharField(max_length=30, null=False)
    content = models.TextField(null=False)
    num = models.IntegerField(default=1)
    total = models.IntegerField(default=1)

    def __str__(self):
        return str(self.id)


class HUser(models.Model):
    # id = models.AutoField(primary_key=True)
    huma_id = models.CharField(primary_key=True, max_length=100, null=False)
    public_key = models.CharField(max_length=100, null=False)

    def __str__(self):
        return str(self.id)

class StartTime(models.Model):
    huma_id = models.CharField(primary_key=True, max_length=100, null=False)
    time = models.FloatField()

class EndTime(models.Model):
    huma_id = models.CharField(primary_key=True, max_length=100, null=False)
    time = models.FloatField()