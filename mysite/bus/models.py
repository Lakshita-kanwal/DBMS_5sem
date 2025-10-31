from django.db import models


class Bus(models.Model):
	registration_number = models.CharField(max_length=64, unique=True)
	capacity = models.PositiveIntegerField(null=True, blank=True)
	active = models.BooleanField(default=True)
	last_mileage = models.PositiveIntegerField(null=True, blank=True)

	def __str__(self):
		return f"{self.registration_number}"


class Driver(models.Model):
	name = models.CharField(max_length=128)
	license_number = models.CharField(max_length=64, blank=True)
	phone = models.CharField(max_length=32, blank=True)

	def __str__(self):
		return self.name


class Stop(models.Model):
	name = models.CharField(max_length=128)
	address = models.CharField(max_length=256, blank=True)
	lat = models.FloatField(null=True, blank=True)
	lng = models.FloatField(null=True, blank=True)

	def __str__(self):
		return self.name


class Route(models.Model):
	name = models.CharField(max_length=128)
	stops = models.ManyToManyField(Stop, through='RouteStop', blank=True)

	def __str__(self):
		return self.name


class RouteStop(models.Model):
	route = models.ForeignKey(Route, on_delete=models.CASCADE)
	stop = models.ForeignKey(Stop, on_delete=models.CASCADE)
	order = models.PositiveIntegerField(default=0)

	class Meta:
		ordering = ['order']

	def __str__(self):
		return f"{self.route.name} - {self.order} - {self.stop.name}"


class Trip(models.Model):
	STATUS_CHOICES = [
		('SCHEDULED', 'Scheduled'),
		('ONGOING', 'Ongoing'),
		('COMPLETED', 'Completed'),
		('CANCELLED', 'Cancelled'),
	]

	route = models.ForeignKey(Route, on_delete=models.PROTECT)
	scheduled_start = models.DateTimeField()
	scheduled_end = models.DateTimeField(null=True, blank=True)
	assigned_bus = models.ForeignKey(Bus, null=True, blank=True, on_delete=models.SET_NULL)
	assigned_driver = models.ForeignKey(Driver, null=True, blank=True, on_delete=models.SET_NULL)
	status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='SCHEDULED')
	notes = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return f"Trip {self.id} - {self.route.name} @ {self.scheduled_start.isoformat()}"
