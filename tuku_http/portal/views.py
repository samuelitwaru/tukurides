import functools

from django.contrib.auth import authenticate, login, logout
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from core.models import Passenger, PaymentMethod, Rider, Tuku, User

from .forms import PassengerForm, PaymentMethodForm, RiderForm, TukuForm

_TUKU_ORDER_FIELDS = {'plate_number', 'type', 'make', 'model', 'is_available', 'rider__user__name'}


def admin_required(view_func):
    @functools.wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('portal:login')
        if request.user.role != User.ADMIN and not request.user.is_superuser:
            return redirect('portal:login')
        return view_func(request, *args, **kwargs)
    return wrapper


def portal_login(request):
    if request.user.is_authenticated and (
        request.user.role == User.ADMIN or request.user.is_superuser
    ):
        return redirect('portal:dashboard')

    error = None
    if request.method == 'POST':
        phone_code = request.POST.get('phone_code', '').strip()
        phone_number = request.POST.get('phone_number', '').strip()
        phone = f'{phone_code}{phone_number}'
        password = request.POST.get('password', '')
        user = authenticate(request, username=phone, password=password)
        if user and (user.role == User.ADMIN or user.is_superuser):
            login(request, user)
            return redirect('portal:dashboard')
        error = 'Invalid credentials or you do not have admin access.'

    return render(request, 'portal/login.html', {'error': error})


def portal_logout(request):
    logout(request)
    return redirect('portal:login')


@admin_required
def dashboard(request):
    return render(request, 'portal/dashboard.html')


# ── Rider CRUD ─────────────────────────────────────────────────────────────

_RIDER_ORDER_FIELDS = {'license_number', 'user__name', 'user__phone'}


@admin_required
def rider_list(request):
    qs = Rider.objects.select_related('user')

    q = request.GET.get('q', '').strip()
    order = request.GET.get('order', 'user__name')

    if q:
        qs = qs.filter(
            Q(user__name__icontains=q) |
            Q(user__phone__icontains=q) |
            Q(license_number__icontains=q)
        )

    if order.lstrip('-') not in _RIDER_ORDER_FIELDS:
        order = 'user__name'
    qs = qs.order_by(order)

    return render(request, 'portal/riders/list.html', {'riders': qs, 'q': q})


@admin_required
def rider_create(request):
    form = RiderForm(request.POST or None)
    if form.is_valid():
        d = form.cleaned_data
        user = User.objects.create_user(
            phone_code=d['phone_code'].strip(),
            phone_number=d['phone_number'].strip(),
            name=d['name'],
            role=User.RIDER,
            password=d['password'],
        )
        Rider.objects.create(user=user, license_number=d['license_number'])
        return redirect('portal:rider_list')
    return render(request, 'portal/riders/form.html', {'form': form, 'title': 'Add Rider'})


@admin_required
def rider_update(request, pk):
    rider = get_object_or_404(Rider, pk=pk)
    initial = {
        'name': rider.user.name,
        'phone_code': rider.user.phone_code,
        'phone_number': rider.user.phone_number,
        'license_number': rider.license_number,
    }
    form = RiderForm(request.POST or None, initial=initial, rider_instance=rider)
    if form.is_valid():
        d = form.cleaned_data
        rider.user.name = d['name']
        rider.user.phone_code = d['phone_code'].strip()
        rider.user.phone_number = d['phone_number'].strip()
        if d['password']:
            rider.user.set_password(d['password'])
        rider.user.save()
        rider.license_number = d['license_number']
        rider.save()
        return redirect('portal:rider_list')
    return render(request, 'portal/riders/form.html', {'form': form, 'title': 'Edit Rider', 'rider': rider})


@admin_required
def rider_delete(request, pk):
    rider = get_object_or_404(Rider, pk=pk)
    if request.method == 'POST':
        rider.delete()
        return redirect('portal:rider_list')
    return render(request, 'portal/riders/delete.html', {'rider': rider})


# ── Tuku CRUD ──────────────────────────────────────────────────────────────

@admin_required
def tuku_list(request):
    qs = Tuku.objects.select_related('rider__user')

    q = request.GET.get('q', '').strip()
    type_filter = request.GET.get('type', '')
    available_filter = request.GET.get('is_available', '')
    order = request.GET.get('order', 'plate_number')

    if q:
        qs = qs.filter(
            Q(plate_number__icontains=q) |
            Q(make__icontains=q) |
            Q(model__icontains=q) |
            Q(rider__user__name__icontains=q)
        )
    if type_filter in (Tuku.PASSENGER, Tuku.CARGO):
        qs = qs.filter(type=type_filter)
    if available_filter in ('1', '0'):
        qs = qs.filter(is_available=available_filter == '1')

    if order.lstrip('-') not in _TUKU_ORDER_FIELDS:
        order = 'plate_number'
    qs = qs.order_by(order)

    return render(request, 'portal/tukus/list.html', {
        'tukus': qs,
        'q': q,
        'type_filter': type_filter,
        'available_filter': available_filter,
        'tuku_types': Tuku.TYPE_CHOICES,
    })


@admin_required
def tuku_create(request):
    form = TukuForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('portal:tuku_list')
    return render(request, 'portal/tukus/form.html', {'form': form, 'title': 'Add Tuku'})


@admin_required
def tuku_update(request, pk):
    tuku = get_object_or_404(Tuku, pk=pk)
    form = TukuForm(request.POST or None, instance=tuku)
    if form.is_valid():
        form.save()
        return redirect('portal:tuku_list')
    return render(request, 'portal/tukus/form.html', {'form': form, 'title': 'Edit Tuku', 'tuku': tuku})


@admin_required
def tuku_delete(request, pk):
    tuku = get_object_or_404(Tuku, pk=pk)
    if request.method == 'POST':
        tuku.delete()
        return redirect('portal:tuku_list')
    return render(request, 'portal/tukus/delete.html', {'tuku': tuku})


# ── PaymentMethod CRUD ──────────────────────────────────────────────────────

_PAYMENT_METHOD_ORDER_FIELDS = {
    'account_number', 'type', 'is_default', 'created_at', 'passenger__user__name',
}


@admin_required
def payment_method_list(request):
    qs = PaymentMethod.objects.select_related('passenger__user')

    q = request.GET.get('q', '').strip()
    type_filter = request.GET.get('type', '')
    default_filter = request.GET.get('is_default', '')
    order = request.GET.get('order', 'passenger__user__name')

    if q:
        qs = qs.filter(
            Q(account_number__icontains=q) |
            Q(passenger__user__name__icontains=q) |
            Q(passenger__user__phone__icontains=q)
        )
    if type_filter == PaymentMethod.MOBILE_MONEY:
        qs = qs.filter(type=type_filter)
    if default_filter in ('1', '0'):
        qs = qs.filter(is_default=default_filter == '1')

    if order.lstrip('-') not in _PAYMENT_METHOD_ORDER_FIELDS:
        order = 'passenger__user__name'
    qs = qs.order_by(order)

    return render(request, 'portal/payment_methods/list.html', {
        'payment_methods': qs,
        'q': q,
        'type_filter': type_filter,
        'default_filter': default_filter,
        'type_choices': PaymentMethod.TYPE_CHOICES,
    })


@admin_required
def payment_method_create(request):
    form = PaymentMethodForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('portal:payment_method_list')
    return render(request, 'portal/payment_methods/form.html', {
        'form': form, 'title': 'Add Payment Method',
    })


@admin_required
def payment_method_update(request, pk):
    payment_method = get_object_or_404(PaymentMethod, pk=pk)
    form = PaymentMethodForm(request.POST or None, instance=payment_method)
    if form.is_valid():
        form.save()
        return redirect('portal:payment_method_list')
    return render(request, 'portal/payment_methods/form.html', {
        'form': form, 'title': 'Edit Payment Method', 'payment_method': payment_method,
    })


@admin_required
def payment_method_delete(request, pk):
    payment_method = get_object_or_404(PaymentMethod, pk=pk)
    if request.method == 'POST':
        payment_method.delete()
        return redirect('portal:payment_method_list')
    return render(request, 'portal/payment_methods/delete.html', {'payment_method': payment_method})


# ── Passenger CRUD ──────────────────────────────────────────────────────────

_PASSENGER_ORDER_FIELDS = {'user__name', 'user__phone', 'otp_verified', 'otp_expires_at'}


@admin_required
def passenger_list(request):
    qs = Passenger.objects.select_related('user')

    q = request.GET.get('q', '').strip()
    verified_filter = request.GET.get('otp_verified', '')
    order = request.GET.get('order', 'user__name')

    if q:
        qs = qs.filter(
            Q(user__name__icontains=q) |
            Q(user__phone__icontains=q)
        )
    if verified_filter in ('1', '0'):
        qs = qs.filter(otp_verified=verified_filter == '1')

    if order.lstrip('-') not in _PASSENGER_ORDER_FIELDS:
        order = 'user__name'
    qs = qs.order_by(order)

    return render(request, 'portal/passengers/list.html', {
        'passengers': qs,
        'q': q,
        'verified_filter': verified_filter,
    })


@admin_required
def passenger_create(request):
    form = PassengerForm(request.POST or None)
    if form.is_valid():
        d = form.cleaned_data
        user = User.objects.create_user(
            phone_code=d['phone_code'].strip(),
            phone_number=d['phone_number'].strip(),
            name=d['name'],
            role=User.PASSENGER,
            password=d['password'],
        )
        Passenger.objects.create(
            user=user,
            otp_verified=d['otp_verified'],
            otp_code=d['otp_code'] or None,
            otp_expires_at=d['otp_expires_at'],
        )
        return redirect('portal:passenger_list')
    return render(request, 'portal/passengers/form.html', {'form': form, 'title': 'Add Passenger'})


@admin_required
def passenger_update(request, pk):
    passenger = get_object_or_404(Passenger, pk=pk)
    initial = {
        'name': passenger.user.name,
        'phone_code': passenger.user.phone_code,
        'phone_number': passenger.user.phone_number,
        'otp_verified': passenger.otp_verified,
        'otp_code': passenger.otp_code,
        'otp_expires_at': passenger.otp_expires_at,
    }
    form = PassengerForm(request.POST or None, initial=initial, passenger_instance=passenger)
    if form.is_valid():
        d = form.cleaned_data
        passenger.user.name = d['name']
        passenger.user.phone_code = d['phone_code'].strip()
        passenger.user.phone_number = d['phone_number'].strip()
        if d['password']:
            passenger.user.set_password(d['password'])
        passenger.user.save()
        passenger.otp_verified = d['otp_verified']
        passenger.otp_code = d['otp_code'] or None
        passenger.otp_expires_at = d['otp_expires_at']
        passenger.save()
        return redirect('portal:passenger_list')
    return render(request, 'portal/passengers/form.html', {
        'form': form, 'title': 'Edit Passenger', 'passenger': passenger,
    })


@admin_required
def passenger_delete(request, pk):
    passenger = get_object_or_404(Passenger, pk=pk)
    if request.method == 'POST':
        passenger.delete()
        return redirect('portal:passenger_list')
    return render(request, 'portal/passengers/delete.html', {'passenger': passenger})
