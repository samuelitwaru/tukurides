from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def sort_url(context, field):
    request = context['request']
    params = request.GET.copy()
    current = params.get('order', '')
    params['order'] = f'-{field}' if current == field else field
    return '?' + params.urlencode()


@register.simple_tag(takes_context=True)
def sort_icon(context, field):
    current = context['request'].GET.get('order', '')
    if current == field:
        return '↑'
    if current == f'-{field}':
        return '↓'
    return ''
