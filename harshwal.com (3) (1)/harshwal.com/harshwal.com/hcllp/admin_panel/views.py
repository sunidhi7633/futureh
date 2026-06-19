from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import NoReverseMatch, reverse

from core.models import AboutSection, Service, ServiceSection, Stat


def _safe_reverse(name: str, default: str = "#") -> str:
    try:
        return reverse(name)
    except NoReverseMatch:
        return default


@staff_member_required
def dashboard(request):
    context = {
        'active': 'dashboard',
        'stats': {
            'total_services': Service.objects.count(),
            'total_stats': Stat.objects.count(),
        },
    }
    return render(request, 'admin_panel/dashboard.html', context)


@staff_member_required
def about_section(request):
    about = AboutSection.objects.first()

    if request.method == 'POST':
        if about is None:
            about = AboutSection.objects.create(
                subtitle=request.POST.get('subtitle', ''),
                title=request.POST.get('title', ''),
                description=request.POST.get('description', ''),
                image=request.FILES.get('image'),
            )
        else:
            about.subtitle = request.POST.get('subtitle', about.subtitle)
            about.title = request.POST.get('title', about.title)
            about.description = request.POST.get('description', about.description)
            about.feature1_title = request.POST.get('feature1_title', about.feature1_title)
            about.feature1_text = request.POST.get('feature1_text', about.feature1_text)
            about.feature2_title = request.POST.get('feature2_title', about.feature2_title)
            about.feature2_text = request.POST.get('feature2_text', about.feature2_text)
            about.button_text = request.POST.get('button_text', about.button_text)
            about.button_link = request.POST.get('button_link', about.button_link)
            about.badge_number = request.POST.get('badge_number', about.badge_number)
            about.badge_text = request.POST.get('badge_text', about.badge_text)

            if request.FILES.get('image'):
                about.image = request.FILES['image']

            about.save()

        return redirect('admin_panel:about_section')

    return render(
        request,
        'admin_panel/sections/about_section.html',
        {
            'active': 'about_section',
            'about': about,
        },
    )


@staff_member_required
def services_section(request):
    header = ServiceSection.objects.first()

    if request.method == 'POST':
        if header is None:
            header = ServiceSection.objects.create(
                subtitle=request.POST.get('subtitle', ''),
                title=request.POST.get('title', ''),
            )
        else:
            header.subtitle = request.POST.get('subtitle', header.subtitle)
            header.title = request.POST.get('title', header.title)
            header.save()

        return redirect('admin_panel:services_section')

    services = Service.objects.all().order_by('order', 'id')

    return render(
        request,
        'admin_panel/sections/services_section.html',
        {
            'active': 'services_section',
            'header': header,
            'services': services,
        },
    )


@staff_member_required
def search_index(request):
    search_data = [
        {
            'title': 'Dashboard',
            'description': 'Admin overview',
            'type': 'Page',
            'url': _safe_reverse('admin_panel:dashboard'),
            'icon': 'fa-tachometer-alt',
            'tags': ['dashboard'],
        },
        {
            'title': 'About Section',
            'description': 'Homepage about section',
            'type': 'Section',
            'url': _safe_reverse('admin_panel:about_section'),
            'icon': 'fa-info-circle',
            'tags': ['about', 'homepage'],
        },
        {
            'title': 'Services Section',
            'description': 'Homepage services header and list',
            'type': 'Section',
            'url': _safe_reverse('admin_panel:services_section'),
            'icon': 'fa-briefcase',
            'tags': ['services', 'homepage'],
        },
    ]

    for service in Service.objects.all():
        search_data.append(
            {
                'title': service.title,
                'description': (service.description or '')[:100],
                'type': 'Service',
                'url': _safe_reverse('admin_panel:dashboard'),
                'icon': 'fa-cogs',
                'tags': ['service', service.title.lower()],
            }
        )

    return JsonResponse(search_data, safe=False)
