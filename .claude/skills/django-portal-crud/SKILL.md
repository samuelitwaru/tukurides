---
noteId: "9f39f910674f11f18061f52d3873078d"
tags: []
name: "django-portal-crud"
description: "Generates complete CRUD features (filterable/sortable list table, create form, update form, delete confirmation page) for a Django model inside the TukuRides admin portal. Use this skill whenever the user asks to: - \"add CRUD for [Model]\" or \"create list/create/edit/delete for [Model]\" - \"wire up [Model] to the portal\" or \"hook up the [X] menu\" - \"make [Model] manageable in the admin portal\" - add a new section under any sidebar menu item (Riders, Passengers, Orders, Payment Methods, etc.) - build portal pages around an existing Django model Trigger even if the user doesn't say \"CRUD\" explicitly — requests like \"I want to manage Riders from the portal\" or \"let me see a list of Orders\" are the same thing.\n"

---

## What this skill produces

For a model named `Rider`, for example, you produce exactly these files/changes:

1. `RiderForm` added to `portal/forms.py`
2. Four view functions added to `portal/views.py` — `rider_list`, `rider_create`, `rider_update`, `rider_delete`
3. Four URL patterns added to `portal/urls.py`
4. Three templates: `portal/templates/portal/riders/list.html`, `form.html`, `delete.html`
5. The sidebar link in `sidebar.html` updated to point to the list URL and highlight correctly

---

## Step 1 — Read the model

Read `tuku_http/core/models.py`. For the target model, note:

- **All field types**: CharField, ForeignKey, BooleanField, DecimalField, DateTimeField, URLField, etc.
- **Choice fields**: fields with `choices=` → become dropdown filters in the list view
- **FK fields**: need `select_related()` in the list view and FK widget in the form
- **Auto/computed fields** (`auto_now_add=True`, `editable=False`, or computed in `save()`): exclude from the form
- **Optional fields** (`null=True, blank=True`): mark as optional in the form label

---

## Step 2 — Plan the output before writing

Decide:

| Concern | Decision |
|---|---|
| **Form fields** | All writable fields (exclude auto/computed ones) |
| **Table columns** | 5–7 most useful fields for at-a-glance scanning, always + Actions |
| **Search fields** | Name/identifier/text fields searched with `__icontains` via `Q()` |
| **Dropdown filters** | One per `choices` field; Yes/No for BooleanFields where filtering makes sense |
| **Sortable columns** | All table columns except Actions; FK columns sort via relation (e.g. `rider__user__name`) |
| **Default sort** | The most natural identifier field (plate_number, name, phone, etc.) |
| **select_related** | All FK fields on the model |

---

## Step 3 — Add the form to `portal/forms.py`

Read the file first, then append:

```python
class <Entity>Form(forms.ModelForm):
    class Meta:
        model = <Entity>
        fields = [<writable_fields>]
        widgets = {
            # CharField / TextField  → TextInput(attrs={'class': _INPUT, 'placeholder': '...'})
            # ForeignKey             → Select(attrs={'class': _SELECT})
            # choices CharField      → Select(attrs={'class': _SELECT})
            # BooleanField           → CheckboxInput(attrs={'class': 'w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500'})
            # URLField               → URLInput(attrs={'class': _INPUT})
            # DecimalField/IntField  → NumberInput(attrs={'class': _INPUT})
        }
```

`_INPUT` and `_SELECT` constants are already defined in `forms.py` — reuse them, don't redefine.

---

## Step 4 — Add the views to `portal/views.py`

Read the file first. Add the import for the new model at the top, then append four functions.

```python
_<ENTITY>_ORDER_FIELDS = {
    '<field1>', '<field2>', '<fk_field>__<related_field>', ...
}

@admin_required
def <entity>_list(request):
    qs = <Entity>.objects.select_related(<fk_paths>)

    q              = request.GET.get('q', '').strip()
    <choice_filter> = request.GET.get('<choice_field>', '')
    order          = request.GET.get('order', '<default_field>')

    if q:
        qs = qs.filter(Q(<text_field>__icontains=q) | Q(<other_field>__icontains=q) | ...)
    if <choice_filter> in (<Entity>.<CHOICE_A>, <Entity>.<CHOICE_B>):
        qs = qs.filter(<choice_field>=<choice_filter>)
    # repeat pattern for each filter

    if order.lstrip('-') not in _<ENTITY>_ORDER_FIELDS:
        order = '<default_field>'
    qs = qs.order_by(order)

    return render(request, 'portal/<entities>/list.html', {
        '<entities>': qs,
        'q': q,
        '<choice_filter>': <choice_filter>,
        '<choice_field>_choices': <Entity>.<CHOICES_LIST>,
    })


@admin_required
def <entity>_create(request):
    form = <Entity>Form(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('portal:<entity>_list')
    return render(request, 'portal/<entities>/form.html', {'form': form, 'title': 'Add <Entity>'})


@admin_required
def <entity>_update(request, pk):
    obj = get_object_or_404(<Entity>, pk=pk)
    form = <Entity>Form(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        return redirect('portal:<entity>_list')
    return render(request, 'portal/<entities>/form.html', {
        'form': form, 'title': 'Edit <Entity>', '<entity>': obj
    })


@admin_required
def <entity>_delete(request, pk):
    obj = get_object_or_404(<Entity>, pk=pk)
    if request.method == 'POST':
        obj.delete()
        return redirect('portal:<entity>_list')
    return render(request, 'portal/<entities>/delete.html', {'<entity>': obj})
```

---

## Step 5 — Add URL patterns to `portal/urls.py`

Read the file first, then add four paths inside `urlpatterns`:

```python
path('<entities>/',               views.<entity>_list,   name='<entity>_list'),
path('<entities>/create/',        views.<entity>_create, name='<entity>_create'),
path('<entities>/<int:pk>/',      views.<entity>_update, name='<entity>_update'),
path('<entities>/<int:pk>/delete/', views.<entity>_delete, name='<entity>_delete'),
```

The `create/` path must come **before** `<int:pk>/` so Django's resolver doesn't try to coerce `"create"` to an integer.

---

## Step 6 — Create the templates

Create `tuku_http/portal/templates/portal/<entities>/` and write three files.

### list.html

```html
{% extends 'portal/base.html' %}
{% load portal_tags %}

{% block title %}<Entities> — TukuRides Admin{% endblock %}
{% block page_title %}<Entities>{% endblock %}

{% block header_actions %}
  <a href="{% url 'portal:<entity>_create' %}"
     class="inline-flex items-center gap-2 bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-medium px-4 py-2 rounded-lg transition-colors">
    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
    </svg>
    Add <Entity>
  </a>
{% endblock %}

{% block content %}
  <!-- Filter bar -->
  <form method="get" class="bg-white border border-slate-200 rounded-xl p-4 mb-5 flex flex-wrap gap-3 items-end">
    <div class="flex-1 min-w-48">
      <label class="block text-xs font-medium text-slate-500 mb-1">Search</label>
      <input type="text" name="q" value="{{ q }}"
             placeholder="<search hint>..."
             class="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"/>
    </div>
    <!-- One <select> block per choices field or boolean filter -->
    <div class="w-40">
      <label class="block text-xs font-medium text-slate-500 mb-1"><Filter label></label>
      <select name="<field>" class="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500">
        <option value="">All</option>
        {% for value, label in <choices_var> %}
          <option value="{{ value }}" {% if <filter_var> == value %}selected{% endif %}>{{ label }}</option>
        {% endfor %}
      </select>
    </div>
    <button type="submit" class="bg-slate-800 hover:bg-slate-700 text-white text-sm font-medium px-4 py-2 rounded-lg transition-colors">Filter</button>
    {% if q or <filter_var> %}<a href="{% url 'portal:<entity>_list' %}" class="text-sm text-slate-500 hover:text-slate-800 py-2">Clear</a>{% endif %}
  </form>

  <!-- Table -->
  <div class="bg-white border border-slate-200 rounded-xl overflow-hidden">
    <table class="w-full text-sm">
      <thead class="bg-slate-50 border-b border-slate-200">
        <tr>
          {% comment %}One <th> per table column{% endcomment %}
          <th class="text-left px-4 py-3 font-medium text-slate-500">
            <a href="{% sort_url '<field>' %}" class="inline-flex items-center gap-1 hover:text-slate-800">
              <Column label> {% sort_icon '<field>' %}
            </a>
          </th>
          <th class="px-4 py-3"></th> {% comment %}Actions{% endcomment %}
        </tr>
      </thead>
      <tbody class="divide-y divide-slate-100">
        {% for obj in <entities> %}
        <tr class="hover:bg-slate-50 transition-colors">
          {% comment %}One <td> per column{% endcomment %}
          <td class="px-4 py-3 text-right">
            <div class="inline-flex items-center gap-2">
              <a href="{% url 'portal:<entity>_update' obj.pk %}" class="text-xs font-medium text-indigo-600 hover:text-indigo-800">Edit</a>
              <span class="text-slate-300">|</span>
              <a href="{% url 'portal:<entity>_delete' obj.pk %}" class="text-xs font-medium text-red-500 hover:text-red-700">Delete</a>
            </div>
          </td>
        </tr>
        {% empty %}
        <tr><td colspan="<N>" class="px-4 py-12 text-center text-slate-400 text-sm">No <entities> found.</td></tr>
        {% endfor %}
      </tbody>
    </table>
    <div class="px-4 py-3 border-t border-slate-100 text-xs text-slate-400">
      {{ <entities>.count }} record{{ <entities>.count|pluralize }}
    </div>
  </div>
{% endblock %}
```

**Cell rendering rules:**
- `choices` fields → coloured badge chips: `bg-blue-100 text-blue-700`, `bg-amber-100 text-amber-700`, `bg-emerald-100 text-emerald-700`, etc.
- BooleanField → `<span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Yes` or grey dot + No
- `plate_number` / codes → `font-mono font-medium`
- FK fields → display `obj.<fk_field>.<display_field>` (e.g. `obj.rider.user.name`)

### form.html

```html
{% extends 'portal/base.html' %}

{% block title %}{{ title }} — TukuRides Admin{% endblock %}
{% block page_title %}{{ title }}{% endblock %}

{% block content %}
<div class="max-w-2xl">
  <div class="bg-white border border-slate-200 rounded-xl p-6">
    <form method="post" novalidate>
      {% csrf_token %}
      <div class="grid grid-cols-2 gap-4 mb-4">
        {% comment %}
        For each form field:
          - Most fields: label + widget + optional error (col-span-1)
          - URL/long text fields: col-span-2
          - BooleanField checkboxes: col-span-2, rendered inline with label to the right
        {% endcomment %}
        <div>
          <label class="block text-sm font-medium text-slate-700 mb-1"><Field label></label>
          {{ form.<field> }}
          {% if form.<field>.errors %}<p class="mt-1 text-xs text-red-500">{{ form.<field>.errors.0 }}</p>{% endif %}
        </div>
        <div class="col-span-2 flex items-center gap-3">
          {{ form.<bool_field> }}
          <label class="text-sm font-medium text-slate-700"><Bool label></label>
        </div>
      </div>
      <div class="flex items-center gap-3 pt-2 border-t border-slate-100">
        <button type="submit" class="bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-medium px-5 py-2 rounded-lg transition-colors">
          {% if <entity> %}Save changes{% else %}Create <Entity>{% endif %}
        </button>
        <a href="{% url 'portal:<entity>_list' %}" class="text-sm text-slate-500 hover:text-slate-800 transition-colors">Cancel</a>
      </div>
    </form>
  </div>
</div>
{% endblock %}
```

### delete.html

```html
{% extends 'portal/base.html' %}

{% block title %}Delete <Entity> — TukuRides Admin{% endblock %}
{% block page_title %}Delete <Entity>{% endblock %}

{% block content %}
<div class="max-w-md">
  <div class="bg-white border border-slate-200 rounded-xl p-6">
    <div class="flex items-start gap-4 mb-6">
      <div class="flex-shrink-0 w-10 h-10 rounded-full bg-red-100 flex items-center justify-center">
        <svg class="w-5 h-5 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M12 9v2m0 4h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/>
        </svg>
      </div>
      <div>
        <h2 class="text-base font-semibold text-slate-800">Are you sure?</h2>
        <p class="text-sm text-slate-500 mt-1">This will permanently delete this <entity>. This action cannot be undone.</p>
      </div>
    </div>
    <!-- Summary card: show 3–5 key fields so the user can confirm they're deleting the right record -->
    <div class="bg-slate-50 border border-slate-200 rounded-lg px-4 py-3 mb-6 text-sm space-y-1.5">
      {% comment %}One row per key field: label left, value right{% endcomment %}
      <div class="flex justify-between">
        <span class="text-slate-500"><Field label></span>
        <span class="text-slate-700">{{ <entity>.<field> }}</span>
      </div>
    </div>
    <div class="flex items-center gap-3">
      <form method="post">
        {% csrf_token %}
        <button type="submit" class="bg-red-600 hover:bg-red-500 text-white text-sm font-medium px-5 py-2 rounded-lg transition-colors">Yes, delete</button>
      </form>
      <a href="{% url 'portal:<entity>_list' %}" class="text-sm text-slate-500 hover:text-slate-800 transition-colors">Cancel</a>
    </div>
  </div>
</div>
{% endblock %}
```

---

## Step 7 — Update `sidebar.html`

Read `portal/templates/portal/sidebar.html`. Find the comment for the target entity (e.g., `<!-- Riders -->`). Change:

```html
<a href="#"
   class="... {% if url_name == '<old_name>' %}...{% endif %}">
```

to:

```html
<a href="{% url 'portal:<entity>_list' %}"
   class="... {% if url_name == '<entity>_list' or url_name == '<entity>_create' or url_name == '<entity>_update' or url_name == '<entity>_delete' %}bg-indigo-600 text-white{% else %}text-slate-400 hover:bg-slate-800 hover:text-white{% endif %}">
```

---

## Step 8 — Verify

```bash
cd tuku_http
python manage.py check
```

Fix any errors before reporting done. Common issues: missing import for the model in `views.py`, missing `from django.db.models import Q` if not already imported, template directory not created.

---

## Naming conventions reference

| Concept | Pattern | Example (Rider) |
|---|---|---|
| URL prefix | lowercase plural | `riders/` |
| URL names | `<entity>_list` / `_create` / `_update` / `_delete` | `rider_list` |
| Template dir | `portal/templates/portal/<plural>/` | `portal/riders/` |
| Form class | `<Entity>Form` | `RiderForm` |
| View names | `<entity>_list` etc. | `rider_list` |
| Context list var | plural | `riders` |
| Context detail var | singular | `rider` |
| Order fields set | `_<ENTITY>_ORDER_FIELDS` | `_RIDER_ORDER_FIELDS` |
| Sidebar comment | `<!-- <Entity> -->` | `<!-- Riders -->` |

---

## Key rules (the why)

- **`@admin_required` on every view** — the portal is only for admins; unauthenticated access would expose all data
- **`get_object_or_404` on update/delete** — returns a clean 404 instead of a 500 if the PK doesn't exist
- **`select_related` on list views** — avoids N+1 queries when displaying FK-related fields in the table
- **`_<ENTITY>_ORDER_FIELDS` whitelist** — prevents arbitrary ORM field injection via `?order=` query param
- **DELETE only on POST** — GET shows the confirmation page; this prevents accidental deletion from link prefetching or history navigation
- **`create/` before `<int:pk>/` in URL order** — Django tries patterns in order; `"create"` must not be coerced to an integer
- **`{% load portal_tags %}`** on list templates — `sort_url` and `sort_icon` tags live there; forgetting this causes a TemplateSyntaxError
