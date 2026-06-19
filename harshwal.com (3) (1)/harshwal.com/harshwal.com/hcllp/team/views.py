from django.shortcuts import render
from .models import DriveSectionSettings, TeamBottomGridItem, TeamMember, TeamPageSettings


def team_page(request):
    settings_obj   = TeamPageSettings.objects.first()
    members        = TeamMember.objects.filter(is_active=True).order_by('order')
    grid_items     = TeamBottomGridItem.objects.order_by('order')
    drive_settings = DriveSectionSettings.get_settings()
    return render(request, 'team/team.html', {
        'page_settings':  settings_obj,
        'settings':       settings_obj,
        'members':        members,
        'grid_items':     grid_items,
        'drive_settings': drive_settings,
    })
