from datetime import datetime, time
from decimal import Decimal

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from django.db.models import DecimalField, ExpressionWrapper, F, Q, Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from .forms import WashRecordForm
from .models import Service, WashRecord


def _revenue_for(records):
    total = records.aggregate(
        total=Sum(
            ExpressionWrapper(
                F("unit_price") * F("quantity"),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            )
        )
    )["total"]
    return total or Decimal("0.00")


def _local_day_bounds(day):
    start = timezone.make_aware(datetime.combine(day, time.min))
    end = timezone.make_aware(datetime.combine(day, time.max))
    return start, end


@staff_member_required(login_url="/admin/login/")
def dashboard(request):
    if request.method == "POST":
        form = WashRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.unit_price = record.service.price
            record.created_by = request.user
            record.save()
            messages.success(request, "Wash record added.")
            return redirect("carwash:dashboard")
    else:
        form = WashRecordForm()

    today = timezone.localdate()
    today_start, today_end = _local_day_bounds(today)
    month_start, _ = _local_day_bounds(today.replace(day=1))
    paid_records = WashRecord.objects.filter(
        payment_status=WashRecord.PaymentStatus.PAID
    )

    records = WashRecord.objects.select_related("service", "created_by")
    query = request.GET.get("q", "").strip()
    payment = request.GET.get("payment", "")
    if query:
        records = records.filter(
            Q(customer_name__icontains=query) | Q(service__name__icontains=query)
        )
    if payment in WashRecord.PaymentStatus.values:
        records = records.filter(payment_status=payment)

    paginator = Paginator(records, 15)
    page_obj = paginator.get_page(request.GET.get("page"))
    active_services = Service.objects.filter(is_active=True, price__isnull=False)

    return render(request, "carwash/dashboard.html", {
        "form": form,
        "page_obj": page_obj,
        "query": query,
        "payment_filter": payment,
        "total_income": _revenue_for(paid_records),
        "today_income": _revenue_for(
            paid_records.filter(washed_at__range=(today_start, today_end))
        ),
        "month_income": _revenue_for(
            paid_records.filter(washed_at__gte=month_start)
        ),
        "wash_count": WashRecord.objects.count(),
        "paid_count": paid_records.count(),
        "unpaid_count": WashRecord.objects.filter(
            payment_status=WashRecord.PaymentStatus.PENDING
        ).count(),
        "active_service_count": active_services.count(),
        "setup_needed": not active_services.exists(),
        "services": Service.objects.all(),
        "today": today,
    })
