import csv
import io
from django.shortcuts import render, redirect
from django.conf import settings
from django.urls import reverse
from django.utils.dateparse import parse_datetime
from django.contrib import messages
from datetime import datetime

from .forms import UploadCSVForm, TripCreateForm
from .models import Bus, Driver, Stop, Route, RouteStop, Trip
from django.conf import settings


def upload_csv(request):
	"""Upload a CSV that contains rows with a 'type' column and create objects."""
	if request.method == 'POST':
		form = UploadCSVForm(request.POST, request.FILES)
		if form.is_valid():
			f = form.cleaned_data['csv_file']
			data = io.TextIOWrapper(f.file, encoding='utf-8')
			reader = csv.DictReader(data)
			created = {"bus": 0, "driver": 0, "stop": 0, "route": 0, "route_stop": 0}

			def _safe_str(val):
				if val is None:
					return ''
				return str(val).strip()

			def _safe_int(val, default=None):
				v = _safe_str(val)
				if v == '':
					return default
				try:
					return int(v)
				except ValueError:
					return default

			def _safe_float(val, default=None):
				v = _safe_str(val)
				if v == '':
					return default
				try:
					return float(v)
				except ValueError:
					return default

			def _safe_bool(val, default=True):
				v = _safe_str(val)
				if v == '':
					return default
				return v.lower() in ('true', '1', 'yes', 'on')

			for i, row in enumerate(reader, start=1):
				t = _safe_str(row.get('type')).lower()
				try:
					if t == 'bus':
						capacity = _safe_int(row.get('capacity'))
						last_mileage = _safe_int(row.get('last_mileage'))
						active = _safe_bool(row.get('active'), default=True)
						Bus.objects.update_or_create(
							registration_number=_safe_str(row.get('registration_number')),
							defaults={
								'capacity': capacity,
								'active': active,
								'last_mileage': last_mileage,
							},
						)
						created['bus'] += 1
					elif t == 'driver':
						Driver.objects.update_or_create(
							name=_safe_str(row.get('name')),
							defaults={
								'license_number': _safe_str(row.get('license_number')),
								'phone': _safe_str(row.get('phone')),
							},
						)
						created['driver'] += 1
					elif t == 'stop':
						Stop.objects.update_or_create(
							name=_safe_str(row.get('name')),
							defaults={
								'address': _safe_str(row.get('address')),
								'lat': _safe_float(row.get('lat')),
								'lng': _safe_float(row.get('lng')),
							},
						)
						created['stop'] += 1
					elif t == 'route':
						Route.objects.update_or_create(name=_safe_str(row.get('name')))
						created['route'] += 1
					elif t == 'route_stop':
						route_name = _safe_str(row.get('route'))
						stop_name = _safe_str(row.get('stop'))
						order = _safe_int(row.get('order'), default=0)
						if route_name and stop_name:
							route, _ = Route.objects.get_or_create(name=route_name)
							stop, _ = Stop.objects.get_or_create(name=stop_name)
							RouteStop.objects.update_or_create(route=route, stop=stop, defaults={'order': order})
							created['route_stop'] += 1
				except Exception as e:
					# don't skip silently — include row number
					messages.warning(request, f"Row {i}: skipping due to error: {e}")

			messages.success(request, f"Imported: {created}")
			return redirect('bus:upload_csv')
	else:
		form = UploadCSVForm()

	return render(request, 'bus/upload.html', {'form': form})


def create_trip(request):
	if request.method == 'POST':
		form = TripCreateForm(request.POST)
		if form.is_valid():
			route = form.cleaned_data['route']
			start = form.cleaned_data['scheduled_start']
			end = form.cleaned_data['scheduled_end']
			bus = form.cleaned_data['assigned_bus']
			driver = form.cleaned_data['assigned_driver']
			trip = Trip.objects.create(route=route, scheduled_start=start, scheduled_end=end, assigned_bus=bus, assigned_driver=driver)
			messages.success(request, f"Trip {trip.id} created")
			return redirect('bus:assign_trip')
	else:
		form = TripCreateForm()
	# show last 10 trips on the page
	trips = Trip.objects.select_related('route', 'assigned_bus', 'assigned_driver').order_by('-scheduled_start')[:10]
	return render(request, 'bus/assign.html', {'form': form, 'trips': trips})


def dashboard(request):
	trips = Trip.objects.select_related('route', 'assigned_bus', 'assigned_driver').order_by('-scheduled_start')[:100]
	stops = Stop.objects.all()[:1000]
	maps_key = getattr(settings, 'GOOGLE_MAPS_API_KEY', '')
	# build simple google calendar link for each trip in template

	# optionally include roster partial data
	from .roster_view import get_roster_context
	# default roster view is 'week' and start_date comes from GET params if present
	view_type = request.GET.get('roster_view', request.GET.get('view', 'week'))
	# allow passing roster date via year/month/day GET params using same names

	try:
		year = int(request.GET.get('year', 0))
		month = int(request.GET.get('month', 0))
		day = int(request.GET.get('day', 0))
		if year and month and day:
			start_date = datetime(year, month, day).date()
		else:
			start_date = None
	except Exception:
		start_date = None

	roster_ctx = get_roster_context(start_date=start_date, view_type=view_type)

	context = {'trips': trips, 'stops': stops, 'maps_key': maps_key}
	# whether to show roster on dashboard (accept 1/true/yes)
	show_roster_raw = request.GET.get('show_roster', request.GET.get('roster'))
	show_roster = str(show_roster_raw).lower() in ('1', 'true', 'yes', 'on')
	context['show_roster'] = show_roster
	if show_roster:
		context.update(roster_ctx)

	return render(request, 'bus/dashboard.html', context)




# Create your views here.
