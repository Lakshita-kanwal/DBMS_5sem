from django.contrib import admin
from . import models


@admin.register(models.Bus)
class BusAdmin(admin.ModelAdmin):
	list_display = ('registration_number', 'capacity', 'active', 'last_mileage')
	search_fields = ('registration_number',)


@admin.register(models.Driver)
class DriverAdmin(admin.ModelAdmin):
	list_display = ('name', 'license_number', 'phone')
	search_fields = ('name', 'license_number')


@admin.register(models.Stop)
class StopAdmin(admin.ModelAdmin):
	list_display = ('name', 'address', 'lat', 'lng')


class RouteStopInline(admin.TabularInline):
	model = models.RouteStop
	extra = 1


@admin.register(models.Route)
class RouteAdmin(admin.ModelAdmin):
	list_display = ('name',)
	inlines = (RouteStopInline,)


@admin.register(models.Trip)
class TripAdmin(admin.ModelAdmin):
	list_display = ('id', 'route', 'scheduled_start', 'assigned_bus', 'assigned_driver', 'status')
	list_filter = ('status', 'route')
	search_fields = ('route__name',)
