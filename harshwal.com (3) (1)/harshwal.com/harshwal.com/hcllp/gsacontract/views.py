from django.shortcuts import render

from .models import (
    GSAContractPeriod, GSAHeroSettings, GSALaborDetailGroup,
    GSAMainContent, GSAPricingCell, GSAPricingColumn, GSAPricingRow,
)


def gsa_page(request):
    hero            = GSAHeroSettings.objects.first()
    main_content    = GSAMainContent.objects.first()
    contract_period = GSAContractPeriod.objects.first()
    rows            = GSAPricingRow.objects.order_by('order')
    columns         = GSAPricingColumn.objects.order_by('order')

    matrix = []
    for row in rows:
        sin_list = [c.strip() for c in row.sin_codes.splitlines() if c.strip()]
        cells = []
        for col in columns:
            cell = GSAPricingCell.objects.filter(row=row, column=col).first()
            cells.append({'col': col, 'price': cell.price if cell else None})
        matrix.append({'row': row, 'sin_codes': sin_list, 'cells': cells})

    groups = GSALaborDetailGroup.objects.prefetch_related('fields').order_by('order')

    return render(request, 'gsacontract/gsa.html', {
        'hero':            hero,
        'main_content':    main_content,
        'contract_period': contract_period,
        'columns':         columns,
        'matrix':          matrix,
        'groups':          groups,
    })
