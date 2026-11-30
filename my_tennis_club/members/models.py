from django.db import models

class Member(models.Model):
  firstname = models.CharField(max_length=255)
  lastname = models.CharField(max_length=255)
  phone = models.CharField(max_length=20, null=True, blank=True)
  joined_date = models.DateField(null=True)
  date_of_birth = models.DateField(null=True, blank=True)

  def __str__(self):
    return f"{self.firstname} {self.lastname}"