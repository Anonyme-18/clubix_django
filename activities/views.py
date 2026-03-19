from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render
from .models import Event, EventRegistration
from clubs.models import Club


def event_list(request):
    """List upcoming events."""
    now = timezone.now()
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', 'all').strip()

    all_events = Event.objects.select_related('club').filter(club__status=Club.STATUS_APPROVED)
    events = all_events

    if query:
        events = events.filter(title__icontains=query)

    if status_filter == 'upcoming':
        events = events.filter(date__gte=now)
    elif status_filter == 'past':
        events = events.filter(date__lt=now)

    context = {
        'events': events,
        'query': query,
        'status_filter': status_filter,
        'total_events': all_events.count(),
        'upcoming_events': all_events.filter(date__gte=now).count(),
        'past_events': all_events.filter(date__lt=now).count(),
        'now': now,
    }
    return render(request, 'activities/events.html', context)


@login_required
def register_event(request, pk):
    """Register for an event."""
    event = get_object_or_404(Event, pk=pk)

    if EventRegistration.objects.filter(user=request.user, event=event).exists():
        messages.warning(request, f'Vous êtes déjà inscrit à "{event.title}".')
    else:
        EventRegistration.objects.create(user=request.user, event=event)
        messages.success(request, f'Inscription confirmée pour "{event.title}" !')

    return redirect('activities:events')
