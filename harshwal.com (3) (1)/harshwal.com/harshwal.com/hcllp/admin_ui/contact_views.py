from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from django import forms as django_forms

from contact.models import ContactSubmission, ContactPageSettings, OfficeLocation
from contact.forms import ContactPageSettingsForm
from chatbot.models import ChatLead, ChatMessage, ChatSession


class OfficeLocationForm(django_forms.ModelForm):
    class Meta:
        model = OfficeLocation
        fields = [
            'title', 'address', 'phone',
            'opening_hours', 'closing_hours',
            'media_type', 'image', 'image_alt', 'video_url', 'video_file', 'video_title',
            'map_url', 'map_embed_url',
            'order', 'is_active',
        ]
        widgets = {
            'title':         django_forms.TextInput(attrs={'class': 'form-control'}),
            'address':       django_forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'phone':         django_forms.TextInput(attrs={'class': 'form-control'}),
            'opening_hours': django_forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Mon–Fri: 9:00 AM'}),
            'closing_hours': django_forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 5:30 PM'}),
            'media_type':    django_forms.Select(attrs={'class': 'form-select', 'id': 'id_office_media_type'}),
            'image':         django_forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'image_alt':     django_forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Harshwal Los Angeles office exterior (for SEO & accessibility)'}),
            'video_url':     django_forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.youtube.com/embed/VIDEO_ID'}),
            'video_file':    django_forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'video_title':   django_forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Harshwal Los Angeles office tour video (for screen readers)'}),
            'map_url':       django_forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://maps.google.com/...'}),
            'map_embed_url': django_forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.google.com/maps/embed?pb=...'}),
            'order':         django_forms.NumberInput(attrs={'class': 'form-control'}),
            'is_active':     django_forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


def _is_staff(user) -> bool:
    return bool(user and user.is_authenticated and (user.is_staff or user.is_superuser))


staff_required = user_passes_test(_is_staff, login_url="admin_panel:login")


# ── Submissions list ───────────────────────────────────────────────────────────

@staff_required
def contact_submissions(request):
    qs = ContactSubmission.objects.all()
    q  = request.GET.get('q', '').strip()
    read_filter = request.GET.get('read', '')

    if q:
        qs = qs.filter(
            Q(first_name__icontains=q) | Q(last_name__icontains=q) |
            Q(email__icontains=q) | Q(entity_name__icontains=q)
        )
    if read_filter == 'unread':
        qs = qs.filter(is_read=False)
    elif read_filter == 'read':
        qs = qs.filter(is_read=True)

    paginator = Paginator(qs, 25)
    page_obj  = paginator.get_page(request.GET.get('page', 1))
    unread_count = ContactSubmission.objects.filter(is_read=False).count()

    return render(request, 'admin_panel/sections/contact_submissions.html', {
        'page_obj': page_obj,
        'q': q,
        'read_filter': read_filter,
        'unread_count': unread_count,
        'active': 'contact',
    })


# ── Submission detail ──────────────────────────────────────────────────────────

@staff_required
def contact_submission_detail(request, pk):
    submission = get_object_or_404(ContactSubmission, pk=pk)

    if not submission.is_read:
        submission.is_read = True
        submission.save(update_fields=['is_read'])

    if request.method == 'POST' and request.POST.get('action') == 'delete':
        submission.delete()
        messages.success(request, 'Submission deleted.')
        return redirect('admin_panel:contact_submissions')

    # Pull the linked visitor session + full ordered page journey
    visitor_session = submission.visitor_session
    page_visits = (
        visitor_session.page_visits.order_by('timestamp')
        if visitor_session else []
    )

    return render(request, 'admin_panel/sections/contact_submission_detail.html', {
        'sub':             submission,
        'visitor_session': visitor_session,
        'page_visits':     page_visits,
        'active':          'contact',
    })


# ── Contact Page Settings (hero) ───────────────────────────────────────────────

@staff_required
def contact_settings(request):
    settings = ContactPageSettings.get_settings()

    if request.method == 'POST':
        form = ContactPageSettingsForm(request.POST, request.FILES, instance=settings)
        if form.is_valid():
            form.save()
            messages.success(request, 'Contact page settings saved.')
            return redirect('admin_panel:contact_settings')
    else:
        form = ContactPageSettingsForm(instance=settings)

    return render(request, 'admin_panel/sections/contact_settings.html', {
        'form': form,
        'settings': settings,
        'active': 'contact',
    })


# ── Office Locations CRUD ──────────────────────────────────────────────────────

@staff_required
def office_list(request):
    offices = OfficeLocation.objects.order_by('order', 'pk')
    return render(request, 'admin_panel/sections/office_list.html', {
        'offices': offices,
        'active': 'contact',
    })


@staff_required
def office_add(request):
    if request.method == 'POST':
        form = OfficeLocationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Office location added.')
            return redirect('admin_panel:office_list')
    else:
        form = OfficeLocationForm()
    return render(request, 'admin_panel/sections/office_form.html', {
        'form': form,
        'page_title': 'Add Office Location',
        'active': 'contact',
    })


@staff_required
def office_edit(request, pk):
    office = get_object_or_404(OfficeLocation, pk=pk)
    if request.method == 'POST':
        form = OfficeLocationForm(request.POST, request.FILES, instance=office)
        if form.is_valid():
            form.save()
            messages.success(request, 'Office location updated.')
            return redirect('admin_panel:office_list')
    else:
        form = OfficeLocationForm(instance=office)
    return render(request, 'admin_panel/sections/office_form.html', {
        'form': form,
        'office': office,
        'page_title': f'Edit — {office.title}',
        'active': 'contact',
    })


@staff_required
def office_delete(request, pk):
    office = get_object_or_404(OfficeLocation, pk=pk)
    if request.method == 'POST':
        office.delete()
        messages.success(request, 'Office location deleted.')
        return redirect('admin_panel:office_list')
    return render(request, 'admin_panel/sections/office_delete.html', {
        'office': office,
        'active': 'contact',
    })


# ── Chat Leads ─────────────────────────────────────────────────────────────────

@staff_required
def chat_leads(request):
    qs = ChatLead.objects.select_related('session').order_by('-created_at')
    q = request.GET.get('q', '').strip()
    service_filter = request.GET.get('service', '').strip()

    if q:
        qs = qs.filter(Q(email__icontains=q) | Q(phone__icontains=q) | Q(message__icontains=q))
    if service_filter:
        qs = qs.filter(service=service_filter)

    paginator = Paginator(qs, 25)
    page_obj  = paginator.get_page(request.GET.get('page', 1))

    services = ChatLead.objects.values_list('service', flat=True).distinct().order_by('service')

    return render(request, 'admin_panel/sections/chat_leads.html', {
        'page_obj': page_obj,
        'q': q,
        'service_filter': service_filter,
        'services': services,
        'total': qs.count(),
        'active': 'contact',
    })


# ── Chatbot Analytics ───────────────────────────────────────────────────────────

@staff_required
def chatbot_analytics(request):
    from django.db.models import Count, Avg
    from django.db.models.functions import TruncDate, TruncHour
    from django.utils import timezone
    from django.http import HttpResponse
    import datetime, csv

    days  = int(request.GET.get('days', 30))
    since = timezone.now() - datetime.timedelta(days=days)

    # CSV export of all user questions
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="chatbot_questions_{days}days.csv"'
        writer = csv.writer(response)
        writer.writerow(['Timestamp', 'Session', 'Question', 'Detected Service', 'Page'])
        qs_exp = ChatMessage.objects.filter(
            role='user', timestamp__gte=since
        ).select_related('session').order_by('-timestamp')
        for m in qs_exp.iterator():
            writer.writerow([m.timestamp, m.session.session_id, m.content, m.detected_service, m.page_context])
        return response

    user_msgs = ChatMessage.objects.filter(role='user', timestamp__gte=since)

    # --- Summary stats ---
    total_questions   = user_msgs.count()
    total_sessions    = ChatSession.objects.filter(created_at__gte=since).count()
    total_leads       = ChatLead.objects.filter(created_at__gte=since).count()
    avg_msgs_per_sess = (
        ChatMessage.objects.filter(role='user', timestamp__gte=since)
        .values('session').annotate(c=Count('id')).aggregate(avg=Avg('c'))['avg'] or 0
    )

    # --- Questions per service (the core insight) ---
    service_breakdown = list(
        user_msgs.exclude(detected_service='')
        .values('detected_service')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    # Add 'general' bucket
    general_count = user_msgs.filter(detected_service='').count() + \
                    user_msgs.filter(detected_service='general').count()
    if general_count:
        service_breakdown.append({'detected_service': 'general', 'count': general_count})

    # --- Daily conversation volume ---
    daily = list(
        user_msgs
        .annotate(day=TruncDate('timestamp'))
        .values('day').annotate(count=Count('id')).order_by('day')
    )
    for d in daily:
        d['day'] = str(d['day'])

    # --- Top questions per service (most asked verbatim questions) ---
    top_questions = list(
        user_msgs.values('content', 'detected_service')
        .annotate(count=Count('id'))
        .order_by('-count')[:30]
    )

    # --- Top pages where chatbot was used ---
    top_pages = list(
        user_msgs.exclude(page_context='')
        .values('page_context')
        .annotate(count=Count('id'))
        .order_by('-count')[:10]
    )

    # --- Hour-of-day heatmap (when do visitors chat?) ---
    hourly = list(
        user_msgs
        .annotate(hr=TruncHour('timestamp'))
        .values('hr').annotate(count=Count('id')).order_by('hr')
    )
    hour_counts = [0] * 24
    for h in hourly:
        if h['hr']:
            hour_counts[h['hr'].hour] += h['count']

    # --- Sessions with no lead captured (unanswered need) ---
    sessions_with_lead = set(
        ChatLead.objects.filter(created_at__gte=since).values_list('session_id', flat=True)
    )
    sessions_in_range = ChatSession.objects.filter(created_at__gte=since)
    no_lead_sessions = sessions_in_range.exclude(id__in=sessions_with_lead).count()

    # --- Escalation signals (questions mentioning contact/help/speak) ---
    from django.db.models import Q as DQ
    escalation_keywords = ['speak to', 'talk to', 'call me', 'contact', 'email me',
                           'phone', 'representative', 'human', 'agent', 'appointment']
    escalation_filter = DQ()
    for kw in escalation_keywords:
        escalation_filter |= DQ(content__icontains=kw)
    escalation_msgs = list(
        user_msgs.filter(escalation_filter)
        .values('content', 'detected_service', 'timestamp')
        .order_by('-timestamp')[:20]
    )

    return render(request, 'admin_panel/sections/chatbot_analytics.html', {
        'active':            'chatbot_analytics',
        'days':              days,
        'total_questions':   total_questions,
        'total_sessions':    total_sessions,
        'total_leads':       total_leads,
        'avg_msgs':          round(float(avg_msgs_per_sess), 1),
        'no_lead_sessions':  no_lead_sessions,
        'service_breakdown': service_breakdown,
        'daily':             daily,
        'top_questions':     top_questions,
        'top_pages':         top_pages,
        'hour_counts':       hour_counts,
        'escalation_msgs':   escalation_msgs,
    })
