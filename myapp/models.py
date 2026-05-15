from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class route_table(models.Model):
    From= models.CharField(max_length=100)
    To= models.CharField(max_length=100)
    details= models.CharField(max_length=100)


class stop_table(models.Model):
    route=models.ForeignKey(route_table,on_delete=models.CASCADE)
    stopname=models.CharField(max_length=100)
    latitude=models.FloatField()
    longitude=models.FloatField()

class owner_table(models.Model):
    login=models.ForeignKey(User,on_delete=models.CASCADE)
    name=models.CharField(max_length=100)
    phno=models.BigIntegerField()
    email=models.CharField(max_length=100)
    place=models.CharField(max_length=100)
    post=models.CharField(max_length=100)
    pin=models.IntegerField()
    photo=models.FileField()
    status=models.CharField(max_length=100)

class bus_table(models.Model):
    owner=models.ForeignKey(owner_table,on_delete=models.CASCADE)
    name=models.CharField(max_length=100)
    number=models.CharField(max_length=100)
    permit=models.FileField()
    photo=models.FileField()
    latitude=models.FloatField()
    longitude=models.FloatField()
    status=models.CharField(max_length=100)

class driver_table(models.Model):
    login=models.ForeignKey(User,on_delete=models.CASCADE)
    owner=models.ForeignKey(owner_table,on_delete=models.CASCADE)
    name=models.CharField(max_length=100)
    phno=models.BigIntegerField()
    email=models.CharField(max_length=100)
    place=models.CharField(max_length=100)
    post=models.CharField(max_length=100)
    pin=models.IntegerField()
    photo=models.FileField()
    licence=models.FileField()

class schedule_table(models.Model):
    bus=models.ForeignKey(bus_table,on_delete=models.CASCADE)
    route=models.ForeignKey(route_table,on_delete=models.CASCADE)
    time=models.TimeField()

class schedule_details_table(models.Model):
    schedule=models.ForeignKey(schedule_table,on_delete=models.CASCADE)
    stop=models.ForeignKey(stop_table,on_delete=models.CASCADE)
    time=models.TimeField()

class driver_schedule_table(models.Model):
    driver=models.ForeignKey(driver_table,on_delete=models.CASCADE)
    bus=models.ForeignKey(bus_table,on_delete=models.CASCADE)
    date=models.DateField()
    status=models.CharField(max_length=100)


class user_table(models.Model):
    login=models.ForeignKey(User,on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    place = models.CharField(max_length=100)
    post = models.CharField(max_length=100)
    pin = models.IntegerField()
    phno = models.BigIntegerField()
    email = models.CharField(max_length=100)
    photo=models.FileField()
    status = models.CharField(max_length=100)

# class request_buspass(models.Model):
#     student=models.ForeignKey(student_table,on_delete=models.CASCADE)
#     Route=models.ForeignKey(route_table,on_delete=models.CASCADE)
#     date=models.DateField()
#     status=models.CharField(max_length=100)
#     expdate=models.DateField()
#     amount=models.IntegerField()

class complaint_table(models.Model):
   student=models.ForeignKey(user_table,on_delete=models.CASCADE)
   bus=models.ForeignKey(bus_table,on_delete=models.CASCADE)
   date=models.DateField()
   complaint=models.CharField(max_length=100)
   replay=models.CharField(max_length=100)

# class pass_route_table(models.Model):
#     request=models.ForeignKey(request_buspass,on_delete=models.CASCADE)
#     From=models.ForeignKey(stop_table,on_delete=models.CASCADE,related_name='from_stop')
#     to=models.ForeignKey(stop_table,on_delete=models.CASCADE,related_name='to_stop')
#     rate=models.CharField(max_length=100)

class bus_notification_table(models.Model):
    bus=models.ForeignKey(bus_table,on_delete=models.CASCADE)
    date=models.DateField()
    notification=models.CharField(max_length=100)
    details=models.CharField(max_length=100)

class PasswordResetOTP(models.Model):
    email = models.EmailField()
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
