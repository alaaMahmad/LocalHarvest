from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Q
from django.views.decorators.http import require_POST, require_GET
from .models import Produce, Farm
from .forms import ProduceForm, FarmForm
from orders.models import Order, OrderItem
from opportunities.models import Opportunity, OpportunityApplication
from django.http import JsonResponse
from django.conf import settings
from django.core.files.base import ContentFile
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen
import json
import re
from .ai_services import (generate_farm_description,generate_produce_description,suggest_produce_category,)


WIKIMEDIA_API_URL = "https://commons.wikimedia.org/w/api.php"


def wikimedia_produce_search_view(request):
    if not _ai_farmer_allowed(request):
        return JsonResponse(
            {"error": "هذه الميزة متاحة للمزارعين فقط."},
            status=403,
        )

    name = " ".join(request.POST.get("name", "").split())[:150]
    if not name:
        return JsonResponse(
            {"error": "أدخل اسم المحصول أولًا."},
            status=400,
        )

    params = urlencode({
        "action": "query",
        "generator": "search",
        "gsrsearch": name,
        "gsrnamespace": 6,
        "gsrlimit": 12,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata|mime",
        "iiurlwidth": 420,
        "format": "json",
        "formatversion": 2,
    })
    url = f"{WIKIMEDIA_API_URL}?{params}"

    try:
        req = Request(
            url,
            headers={
                "User-Agent": "LocalHarvest/1.0 (crop image search)",
                "Accept": "application/json",
            },
        )
        with urlopen(req, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))

        pages = payload.get("query", {}).get("pages", [])
        results = []
        seen = set()
        allowed_mime_types = {
            "image/jpeg", "image/png", "image/webp", "image/gif"
        }

        def metadata_text(metadata, key, default=""):
            value = metadata.get(key, {}).get("value", default)
            value = re.sub(r"<[^>]*>", " ", str(value or ""))
            value = re.sub(r"\s+", " ", value).strip()
            return value or default

        for page in pages:
            image_info = (page.get("imageinfo") or [{}])[0]
            image_url = image_info.get("url", "")
            thumbnail_url = image_info.get("thumburl") or image_url
            mime_type = image_info.get("mime", "").lower()
            parsed = urlparse(image_url)

            if (
                not image_url
                or image_url in seen
                or parsed.scheme != "https"
                or parsed.hostname != "upload.wikimedia.org"
                or mime_type not in allowed_mime_types
            ):
                continue

            metadata = image_info.get("extmetadata", {})
            title = re.sub(r"^File:", "", page.get("title", ""))
            author = metadata_text(metadata, "Artist", "مساهمو ويكيميديا كومنز")
            license_name = metadata_text(
                metadata, "LicenseShortName", "راجع صفحة الصورة لمعرفة الترخيص"
            )
            license_url = metadata_text(metadata, "LicenseUrl", "")
            source_url = image_info.get("descriptionurl", "")

            seen.add(image_url)
            results.append({
                "title": title,
                "common_name": name,
                "scientific_name": "",
                "image_url": image_url,
                "thumbnail_url": thumbnail_url,
                "author": author,
                "copyright": author,
                "license": license_name,
                "license_url": license_url,
                "source_url": source_url,
            })
            if len(results) >= 4:
                break

        return JsonResponse({"query": name, "results": results})

    except Exception:
        return JsonResponse(
            {
                "error": (
                    "تعذّر البحث عن الصور في ويكيميديا كومنز حاليًا. "
                    "حاول مرة أخرى لاحقًا أو ارفع صورة من جهازك."
                )
            },
            status=502,
        )

@login_required
@require_GET
def wikimedia_farm_search_view(request):
    if not _ai_farmer_allowed(request):
        return JsonResponse(
            {"error": "هذه الميزة متاحة للمزارعين فقط."},
            status=403,
        )

    name = " ".join(request.GET.get("q", "").split())[:150]
    if len(name) < 2:
        return JsonResponse({"results": []})

    params = urlencode({
        "action": "query",
        "generator": "search",
        "gsrsearch": name,
        "gsrnamespace": 6,
        "gsrlimit": 12,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata|mime",
        "iiurlwidth": 420,
        "format": "json",
        "formatversion": 2,
    })
    url = f"{WIKIMEDIA_API_URL}?{params}"

    try:
        req = Request(
            url,
            headers={
                "User-Agent": "LocalHarvest/1.0 (farm image search)",
                "Accept": "application/json",
            },
        )
        with urlopen(req, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))

        pages = payload.get("query", {}).get("pages", [])
        results = []
        seen = set()
        allowed_mime_types = {
            "image/jpeg", "image/png", "image/webp", "image/gif"
        }

        def metadata_text(metadata, key, default=""):
            value = metadata.get(key, {}).get("value", default)
            value = re.sub(r"<[^>]*>", " ", str(value or ""))
            return re.sub(r"\\s+", " ", value).strip() or default

        for page in pages:
            image_info = (page.get("imageinfo") or [{}])[0]
            image_url = image_info.get("url", "")
            thumbnail_url = image_info.get("thumburl") or image_url
            mime_type = image_info.get("mime", "").lower()
            parsed = urlparse(image_url)

            if (
                not image_url
                or image_url in seen
                or parsed.scheme != "https"
                or parsed.hostname != "upload.wikimedia.org"
                or mime_type not in allowed_mime_types
            ):
                continue

            metadata = image_info.get("extmetadata", {})
            title = re.sub(r"^File:", "", page.get("title", ""))
            author = metadata_text(metadata, "Artist", "مساهمو ويكيميديا كومنز")
            license_name = metadata_text(
                metadata, "LicenseShortName", "راجع صفحة الصورة لمعرفة الترخيص"
            )
            license_url = metadata_text(metadata, "LicenseUrl", "")
            source_url = image_info.get("descriptionurl", "")

            seen.add(image_url)
            results.append({
                "title": title,
                "image_url": image_url,
                "thumbnail_url": thumbnail_url,
                "author": author,
                "license": license_name,
                "license_url": license_url,
                "source_url": source_url,
            })
            if len(results) >= 4:
                break

        return JsonResponse({"query": name, "results": results})

    except Exception:
        return JsonResponse(
            {"error": "تعذّر البحث عن صور المزرعة في ويكيميديا كومنز حاليًا. حاول مرة أخرى أو ارفع صورة من جهازك."},
            status=502,
        )


def _download_wikimedia_image(image_url):
    parsed = urlparse(image_url)
    if parsed.scheme != "https" or parsed.hostname != "upload.wikimedia.org":
        raise ValueError("رابط الصورة غير مسموح.")
    req = Request(image_url, headers={"User-Agent": "LocalHarvest/1.0"})
    with urlopen(req, timeout=15) as response:
        content_type = response.headers.get("Content-Type", "").split(";")[0].lower()
        if not content_type.startswith("image/"):
            raise ValueError("الرابط لا يشير إلى صورة.")
        content = response.read(5 * 1024 * 1024 + 1)
    if len(content) > 5 * 1024 * 1024:
        raise ValueError("حجم الصورة أكبر من الحد المسموح.")
    extension = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp", "image/gif": ".gif"}.get(content_type)
    if not extension:
        raise ValueError("صيغة الصورة غير مدعومة.")
    return ContentFile(content), extension

def _ai_farmer_allowed(request):
    profile = getattr(request.user, "profile", None)
    return bool(profile and profile.role == "farmer")


@login_required
@require_POST
def ai_farm_description_view(request):
    if not _ai_farmer_allowed(request):
        return JsonResponse(
            {"error": "هذه الميزة متاحة للمزارعين فقط."},
            status=403,
        )

    name = request.POST.get("name", "").strip()[:150]
    governorate = request.POST.get("governorate", "").strip()[:100]
    area = request.POST.get("area", "").strip()[:100]
    address = request.POST.get("address", "").strip()[:255]
    instructions = request.POST.get("instructions", "").strip()[:1000]

    if not name:
        return JsonResponse(
            {"error": "أدخل اسم المزرعة أولًا."},
            status=400,
        )

    try:
        description = generate_farm_description(
            name, governorate, area, address, instructions
        )
        return JsonResponse({"description": description})
    except Exception:
        return JsonResponse(
            {"error": "تعذّر إنشاء الوصف حاليًا. حاول مرة أخرى لاحقًا."},
            status=502,
        )


@login_required
@require_POST
def ai_produce_description_view(request):
    if not _ai_farmer_allowed(request):
        return JsonResponse(
            {"error": "هذه الميزة متاحة للمزارعين فقط."},
            status=403,
        )

    name = request.POST.get("name", "").strip()[:150]
    category = request.POST.get("category", "").strip()[:100]
    season = request.POST.get("season", "").strip()[:100]
    instructions = request.POST.get("instructions", "").strip()[:1000]

    if not name:
        return JsonResponse(
            {"error": "أدخل اسم المحصول أولًا."},
            status=400,
        )

    try:
        description = generate_produce_description(
            name, category, season, instructions
        )
        return JsonResponse({"description": description})
    except Exception:
        return JsonResponse(
            {"error": "تعذّر إنشاء الوصف حاليًا. حاول مرة أخرى لاحقًا."},
            status=502,
        )


@login_required
@require_POST
def ai_produce_category_view(request):
    if not _ai_farmer_allowed(request):
        return JsonResponse(
            {"error": "هذه الميزة متاحة للمزارعين فقط."},
            status=403,
        )

    name = request.POST.get("name", "").strip()[:150]

    if not name:
        return JsonResponse(
            {"error": "أدخل اسم المحصول أولًا."},
            status=400,
        )

    categories = list(
        Produce.objects.exclude(category="")
        .exclude(category__isnull=True)
        .values_list("category", flat=True)
        .distinct()
    )
    categories = [
        category.strip()
        for category in categories
        if category and category.strip()
    ]

    try:
        result = suggest_produce_category(name, categories)

        if result["matched"]:
            valid_category = next(
                (
                    category
                    for category in categories
                    if category.casefold()
                    == result["category"].casefold()
                ),
                None,
            )

            if valid_category:
                return JsonResponse({
                    "matched": True,
                    "category": valid_category,
                    "suggestion": "",
                    "reason": result.get("reason", ""),
                })

            # لا نقبل تصنيفًا على أنه موجود ما لم يكن في القائمة.
            return JsonResponse({
                "matched": False,
                "category": "",
                "suggestion": (
                    result.get("suggestion")
                    or result.get("category")
                ),
                "reason": (
                    "لم نعثر على تصنيف مطابق ضمن التصنيفات الحالية."
                ),
            })

        suggestion = result.get("suggestion", "").strip()

        if not suggestion:
            return JsonResponse(
                {"error": "لم يُرجع الذكاء الاصطناعي تصنيفًا صالحًا."},
                status=502,
            )

        return JsonResponse({
            "matched": False,
            "category": "",
            "suggestion": suggestion,
            "reason": result.get(
                "reason",
                "لا يوجد تصنيف مناسب ضمن الخيارات الحالية.",
            ),
        })

    except Exception:
        return JsonResponse(
            {
                "error": (
                    "تعذّر اقتراح الفئة حاليًا. "
                    "تحقق من إعدادات الذكاء الاصطناعي وحاول مجددًا."
                )
            },
            status=502,
        )

def produce_list_view(request):
    """Display active produce with search and filter capabilities."""
    produces = Produce.objects.filter(is_active=True).select_related('farm')

    query = request.GET.get('q', '').strip()
    if query:
        produces = produces.filter(
            Q(name__icontains=query) | Q(farm__name__icontains=query)
        )

    category = request.GET.get('category')
    if category:
        produces = produces.filter(category=category)

    governorate = request.GET.get('governorate')
    if governorate:
        produces = produces.filter(farm__governorate=governorate)

    season = request.GET.get('season')
    if season:
        produces = produces.filter(season__icontains=season)

    categories = Produce.objects.values_list('category', flat=True).distinct()
    governorates = Farm.objects.values_list('governorate', flat=True).distinct()
    seasons = Produce.objects.values_list('season', flat=True).distinct()

    context = {
        'produces': produces,
        'categories': categories,
        'governorates': governorates,
        'seasons': seasons,
        'selected_query': query,
    }
    return render(request, 'produce_list.html', context)


def produce_detail_view(request, produce_id):
    """Display details for an active produce item."""
    produce = get_object_or_404(
        Produce, id=produce_id, is_active=True
    )
    return render(request, 'produce_detail.html', {'produce': produce})


def farm_detail_view(request, farm_id):
    """Display an approved farm, its active produce, and its opportunities."""
    farm = get_object_or_404(Farm, id=farm_id, is_approved=True)

    produces = Produce.objects.filter(farm=farm, is_active=True)
    opportunities = Opportunity.objects.filter(farm=farm)

    context = {
        'farm': farm,
        'produces': produces,
        'opportunities': opportunities,
    }
    return render(request, 'farm_detail.html', context)


@login_required
def farmer_dashboard_view(request):
    """Display the logged-in farmer's dashboard."""
    profile = getattr(request.user, 'profile', None)
    if not profile or profile.role != 'farmer':
        messages.error(request, "غير مسموح لك بالدخول، هذه الصفحة خاصة بالمزارعين.")
        return redirect('core:home')

    farmer_farms = Farm.objects.filter(
        farmer=request.user
    ).order_by('-created_at')

    produces = Produce.objects.filter(farm__farmer=request.user)
    orders = Order.objects.filter(farm__farmer=request.user)

    volunteers = OpportunityApplication.objects.filter(
        opportunity__farm__farmer=request.user,
        status='Accepted',
    ).values('volunteer').distinct()

    context = {
        'produce_count': produces.count(),
        'produces': produces.select_related('farm'),
        'opportunities': Opportunity.objects.filter(
            farm__farmer=request.user
        ).select_related('farm').order_by('-created_at'),
        'order_count': orders.count(),
        'volunteer_count': volunteers.count(),
        'farms': farmer_farms,
    }
    return render(request, 'farmer_dashboard.html', context)


@login_required
def add_produce_view(request, farm_id):
    """Allow farmers to add produce to their approved farms."""
    profile = getattr(request.user, 'profile', None)
    if not profile or profile.role != 'farmer':
        return redirect('core:home')

    farm = get_object_or_404(
        Farm,
        id=farm_id,
        farmer=request.user,
        is_approved=True,
    )

    if request.method == 'POST':
        form = ProduceForm(request.POST, request.FILES)
        if form.is_valid():
            produce = form.save(commit=False)
            produce.farm = farm
            selected_image_url = request.POST.get("selected_commons_image_url", "").strip()
            selected_author = request.POST.get("selected_commons_author", "").strip()[:255]
            selected_license = request.POST.get("selected_commons_license", "").strip()[:100]
            selected_license_url = request.POST.get("selected_commons_source_url", "").strip()[:500]

            # A manually uploaded image always takes priority over a database image.
            if form.cleaned_data.get("image"):
                produce.image_attribution = ""
                produce.image_license = ""
                produce.image_source_url = ""
            elif selected_image_url:
                try:
                    image_file, extension = _download_wikimedia_image(selected_image_url)
                    safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "-", produce.name).strip("-") or "produce"
                    produce.image.save(f"commons-{safe_name}{extension}", image_file, save=False)
                    produce.image_attribution = selected_author or "Wikimedia Commons"
                    produce.image_license = selected_license
                    produce.image_source_url = selected_license_url or selected_image_url
                except Exception:
                    form.add_error(None, "تعذّر حفظ الصورة المختارة. جرّب صورة أخرى أو ارفع صورة من جهازك.")
                    return render(request, 'produce_form.html', {'form': form, 'farm': farm})

            produce.save()
            messages.success(request, "تمت إضافة المحصول بنجاح.")
            return redirect('farms:farmer_dashboard')
    else:
        form = ProduceForm()

    return render(
        request,
        'produce_form.html',
        {'form': form, 'farm': farm},
    )


@login_required
def add_farm_view(request):
    """Allow farmers to submit a farm for admin approval."""
    profile = getattr(request.user, 'profile', None)
    if not profile or profile.role != 'farmer':
        return redirect('core:home')

    if request.method == 'POST':
        form = FarmForm(request.POST, request.FILES)
        if form.is_valid():
            farm = form.save(commit=False)
            farm.farmer = request.user
            farm.is_approved = False

            selected_image_url = request.POST.get(
                "selected_commons_farm_image_url", ""
            ).strip()
            selected_author = request.POST.get(
                "selected_commons_farm_author", ""
            ).strip()[:255]
            selected_license = request.POST.get(
                "selected_commons_farm_license", ""
            ).strip()[:100]
            selected_source_url = request.POST.get(
                "selected_commons_farm_source_url", ""
            ).strip()[:500]

            if not form.cleaned_data.get("image") and selected_image_url:
                try:
                    image_file, extension = _download_wikimedia_image(
                        selected_image_url
                    )

                    safe_name = re.sub(
                        r"[^A-Za-z0-9_-]+",
                        "-",
                        farm.name,
                    ).strip("-")[:60] or "farm"

                    farm.image.save(
                        f"commons-farm-{safe_name}{extension}",
                        image_file,
                        save=False,
                    )
                    farm.image_attribution = selected_author or "Wikimedia Commons"
                    farm.image_source_url = selected_source_url or selected_image_url

                except Exception:
                    form.add_error(
                        None,
                        "تعذّر حفظ الصورة المختارة. جرّب صورة أخرى أو ارفع صورة من جهازك.",
                    )
                    return render(
                        request,
                        "farm_form.html",
                        {"form": form},
                    )

            elif form.cleaned_data.get("image"):
                farm.image_attribution = ""
                farm.image_source_url = ""

            farm.save()

            messages.success(request, "تم إرسال المزرعة للمراجعة.")
            return redirect('farms:farmer_dashboard')
    else:
        form = FarmForm()

    return render(request, 'farm_form.html', {'form': form})


def _is_admin_user(user):
    """Check administrator permissions."""
    profile = getattr(user, 'profile', None)
    return user.is_superuser or (
        profile is not None and profile.role == 'admin'
    )


def _farm_has_protected_records(farm):
    """Check whether deleting a farm could remove order or application history."""
    return (
        Order.objects.filter(farm=farm).exists()
        or OrderItem.objects.filter(produce__farm=farm).exists()
        or OpportunityApplication.objects.filter(
            opportunity__farm=farm
        ).exists()
    )


def _produce_has_order_items(produce):
    """Check whether a produce item is referenced by an order item."""
    return OrderItem.objects.filter(produce=produce).exists()


def _opportunity_has_applications(opportunity):
    """Check whether an opportunity has application history."""
    return OpportunityApplication.objects.filter(
        opportunity=opportunity
    ).exists()


@login_required
def admin_dashboard_view(request):
    """Display the admin dashboard and management lists."""
    if not _is_admin_user(request.user):
        messages.error(
            request,
            "غير مسموح لك بالدخول، هذه الصفحة خاصة بمدير النظام."
        )
        return redirect('core:home')

    pending_farms = Farm.objects.filter(
        is_approved=False
    ).select_related('farmer').order_by('-created_at')

    # Group farms by farmer, then sort each farmer's farms by creation date.
    all_farms = Farm.objects.select_related(
        'farmer'
    ).order_by('farmer__username', '-created_at')

    total_farmers = Farm.objects.values('farmer').distinct().count()
    total_produces = Produce.objects.filter(is_active=True).count()
    total_opportunities = Opportunity.objects.filter(status='Open').count()

    all_produces = Produce.objects.select_related(
        'farm'
    ).order_by('-created_at')

    all_opportunities = Opportunity.objects.select_related('farm', 'farm__farmer').order_by('-created_at')
    
    all_customers = User.objects.filter(
    profile__role='customer',
    is_staff=False,
    is_superuser=False,).select_related('profile').order_by('username')

    context = {
        'pending_farms': pending_farms,
        'all_farms': all_farms,
        'total_farmers': total_farmers,
        'total_produces': total_produces,
        'total_opportunities': total_opportunities,
        'all_produces': all_produces,
        'all_opportunities': all_opportunities,
        'all_customers': all_customers,
    }
    return render(request, 'admin_dashboard.html', context)


@login_required
@require_POST
def admin_delete_farm_view(request, farm_id):
    """Allow an admin to delete a farm only when protected records do not exist."""
    if not _is_admin_user(request.user):
        messages.error(request, "غير مسموح لك بهذا الإجراء.")
        return redirect('core:home')

    farm = get_object_or_404(Farm, id=farm_id)

    if _farm_has_protected_records(farm):
        messages.error(
            request,
            "لا يمكن حذف المزرعة لوجود طلبات أو مشاركات مرتبطة بها. "
            "حافظ على السجلات المرتبطة أولاً."
        )
        return redirect('farms:admin_dashboard')

    farm_name = farm.name
    farm.delete()

    messages.success(
        request,
        f"تم حذف المزرعة '{farm_name}' والبيانات التابعة لها."
    )
    return redirect('farms:admin_dashboard')


@login_required
@require_POST
def admin_delete_farmer_account_view(request, farmer_id):
    """Delete a farmer account only when protected records do not exist."""
    if not _is_admin_user(request.user):
        messages.error(request, "غير مسموح لك بهذا الإجراء.")
        return redirect('core:home')

    farmer = get_object_or_404(User, id=farmer_id)
    profile = getattr(farmer, 'profile', None)

    if not profile or profile.role != 'farmer':
        messages.error(request, "الحساب المحدد ليس حساب مزارع.")
        return redirect('farms:admin_dashboard')

    if farmer.is_superuser or farmer.is_staff:
        messages.error(
            request,
            "لا يمكن حذف حساب إداري من خلال إدارة المزارعين."
        )
        return redirect('farms:admin_dashboard')

    if farmer.id == request.user.id:
        messages.error(
            request,
            "لا يمكنك حذف حسابك من خلال هذه العملية."
        )
        return redirect('farms:admin_dashboard')

    has_orders = Order.objects.filter(
        Q(farm__farmer=farmer) | Q(customer=farmer)
    ).exists()

    has_order_items = OrderItem.objects.filter(
        produce__farm__farmer=farmer
    ).exists()

    has_applications = OpportunityApplication.objects.filter(
        Q(opportunity__farm__farmer=farmer) | Q(volunteer=farmer)
    ).exists()

    if has_orders or has_order_items or has_applications:
        messages.error(
            request,
            "لا يمكن حذف حساب المزارع لوجود طلبات أو عناصر طلبات "
            "أو مشاركات مرتبطة به. راجع السجلات المرتبطة أولاً."
        )
        return redirect('farms:admin_dashboard')

    farmer_username = farmer.username
    farmer.delete()

    messages.success(
        request,
        f"تم حذف حساب المزارع '{farmer_username}' والبيانات التابعة له."
    )
    return redirect('farms:admin_dashboard')


@login_required
@require_POST
def admin_delete_produce_view(request, produce_id):
    """Allow admins to delete produce only when it has no order items."""
    if not _is_admin_user(request.user):
        messages.error(request, "غير مسموح لك بهذا الإجراء.")
        return redirect('core:home')

    produce = get_object_or_404(Produce, id=produce_id)

    if _produce_has_order_items(produce):
        messages.error(
            request,
            "لا يمكن حذف هذا المحصول لأنه مرتبط بعناصر طلبات سابقة."
        )
        return redirect('farms:admin_dashboard')

    produce_name = produce.name
    produce.delete()

    messages.success(request, f"تم حذف المحصول '{produce_name}' بنجاح.")
    return redirect('farms:admin_dashboard')


@login_required
@require_POST
def approve_farm_view(request, farm_id):
    """Approve or reject a farm registration."""
    if not _is_admin_user(request.user):
        messages.error(request, "غير مسموح لك بهذا الإجراء.")
        return redirect('core:home')

    farm = get_object_or_404(Farm, id=farm_id)
    action = request.POST.get('action')

    if action == 'approve':
        farm.is_approved = True
        farm.save(update_fields=['is_approved', 'updated_at'])
        messages.success(
            request,
            f"تم اعتماد المزرعة '{farm.name}' بنجاح."
        )

    elif action == 'reject':
        if _farm_has_protected_records(farm):
            messages.error(
                request,
                "لا يمكن رفض وحذف هذه المزرعة لوجود طلبات أو مشاركات مرتبطة بها."
            )
        else:
            farm_name = farm.name
            farm.delete()
            messages.success(
                request,
                f"تم رفض طلب المزرعة '{farm_name}' وإزالته."
            )
    else:
        messages.error(request, "الإجراء المطلوب غير معروف.")

    return redirect('farms:admin_dashboard')


@login_required
@require_POST
def delete_produce_view(request, produce_id):
    """Allow a farmer to delete their produce only when it has no order items."""
    profile = getattr(request.user, 'profile', None)
    if not profile or profile.role != 'farmer':
        messages.error(request, "غير مسموح لك بهذا الإجراء.")
        return redirect('core:home')

    produce = get_object_or_404(
        Produce,
        id=produce_id,
        farm__farmer=request.user,
    )

    if _produce_has_order_items(produce):
        messages.error(
            request,
            "لا يمكن حذف هذا المحصول لأنه مرتبط بعناصر طلبات سابقة."
        )
        return redirect('farms:farmer_dashboard')

    produce_name = produce.name
    produce.delete()

    messages.success(request, f"تم حذف المحصول '{produce_name}' بنجاح.")
    return redirect('farms:farmer_dashboard')


@login_required
@require_POST
def delete_farm_view(request, farm_id):
    """Allow a farmer to delete their farm only when protected records do not exist."""
    profile = getattr(request.user, 'profile', None)
    if not profile or profile.role != 'farmer':
        messages.error(request, "غير مسموح لك بهذا الإجراء.")
        return redirect('core:home')

    farm = get_object_or_404(
        Farm,
        id=farm_id,
        farmer=request.user,
    )

    if _farm_has_protected_records(farm):
        messages.error(
            request,
            "لا يمكن حذف المزرعة لوجود طلبات أو مشاركات مرتبطة بها."
        )
        return redirect('farms:farmer_dashboard')

    farm_name = farm.name
    farm.delete()

    messages.success(
        request,
        f"تم حذف المزرعة '{farm_name}' والبيانات التابعة لها."
    )
    return redirect('farms:farmer_dashboard')


@login_required
@require_POST
def admin_delete_customer_account_view(request, customer_id):
    """Delete a customer account only when no related records exist."""
    if not _is_admin_user(request.user):
        messages.error(request, "غير مسموح لك بهذا الإجراء.")
        return redirect('core:home')

    customer = get_object_or_404(User, id=customer_id)
    profile = getattr(customer, 'profile', None)

    if not profile or profile.role != 'customer':
        messages.error(request, "الحساب المحدد ليس حساب عميل.")
        return redirect('farms:admin_dashboard')

    if customer.is_superuser or customer.is_staff:
        messages.error(
            request,
            "لا يمكن حذف حساب إداري من خلال إدارة العملاء."
        )
        return redirect('farms:admin_dashboard')

    if customer.id == request.user.id:
        messages.error(
            request,
            "لا يمكنك حذف حسابك من خلال هذه العملية."
        )
        return redirect('farms:admin_dashboard')

    has_orders = Order.objects.filter(customer=customer).exists()

    has_applications = OpportunityApplication.objects.filter(
        volunteer=customer
    ).exists()

    if has_orders or has_applications:
        messages.error(
            request,
            "لا يمكن حذف حساب العميل لوجود طلبات أو مشاركات مرتبطة به. "
            "حافظ على السجلات المرتبطة أولاً."
        )
        return redirect('farms:admin_dashboard')

    customer_username = customer.username
    customer.delete()

    messages.success(
        request,
        f"تم حذف حساب العميل '{customer_username}' بنجاح."
    )
    return redirect('farms:admin_dashboard')
