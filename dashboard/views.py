from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from activities.forms import EventForm
from activities.models import Event, EventRegistration
from clubs.forms import ClubProfileForm
from clubs.models import Club, Membership
from activities.utils import generate_qr_code


def _get_managed_club(user):
    if not user.is_authenticated:
        return None

    club = (
        Club.objects.filter(created_by=user)
        .select_related('category')
        .order_by('-created_at')
        .first()
    )
    if club:
        return club

    primary_membership = (
        Membership.objects.select_related('club')
        .filter(user=user, role__in=['president', 'secretary'])
        .order_by('joined_at')
        .first()
    )
    if primary_membership:
        return primary_membership.club

    fallback = (
        Membership.objects.select_related('club')
        .filter(user=user)
        .order_by('joined_at')
        .first()
    )
    return fallback.club if fallback else None


def _user_can_manage_club(user):
    return getattr(user, 'is_club_manager', False) or user.is_school_admin


@login_required
def index(request):
    """Role-based dashboard entrypoint."""
    if request.user.is_school_admin:
        return render(request, 'dashboard/index.html', _school_admin_context())

    if _user_can_manage_club(request.user):
        return render(request, 'dashboard/index.html', _club_manager_context(request.user))

    return render(request, 'dashboard/member.html', _member_context(request.user))


def _school_admin_context():
    now = timezone.now()
    clubs = Club.objects.select_related('category', 'created_by')
    pending_clubs = clubs.filter(status=Club.STATUS_PENDING).order_by('-created_at')

    return {
        'dashboard_type': 'admin',
        'dashboard_title': 'Administration Clubix',
        'total_clubs': clubs.count(),
        'approved_clubs': clubs.filter(status=Club.STATUS_APPROVED).count(),
        'pending_clubs_count': pending_clubs.count(),
        'total_members': Membership.objects.count(),
        'total_events': Event.objects.count(),
        'upcoming_events_count': Event.objects.filter(date__gte=now).count(),
        'total_participants': EventRegistration.objects.count(),
        'pending_clubs': pending_clubs[:8],
        'sidebar_identity_name': 'Administration',
        'sidebar_identity_subtitle': 'Panneau admin',
    }


def _club_manager_context(user):
    now = timezone.now()

    managed_club = _get_managed_club(user)
    club_events = Event.objects.none()
    members = Membership.objects.none()
    upcoming_events = Event.objects.none()
    past_events = Event.objects.none()
    reports = []
    total_participants = 0
    new_members_today = 0

    if managed_club:
        club_events = Event.objects.filter(club=managed_club).select_related('club').order_by('-date')
        upcoming_events = club_events.filter(date__gte=now).order_by('date')
        past_events = club_events.filter(date__lt=now).order_by('-date')
        total_participants = EventRegistration.objects.filter(event__club=managed_club).count()

        members = Membership.objects.filter(club=managed_club).select_related('user')
        today = timezone.localdate()
        new_members_today = members.filter(joined_at__date=today).count()

        for event in past_events[:5]:
            reports.append({
                'event': event,
                'participants': EventRegistration.objects.filter(event=event).count(),
            })

    return {
        'dashboard_type': 'manager',
        'dashboard_title': managed_club.name if managed_club else 'Mon club',
        'managed_club': managed_club,
        'club_members': members,
        'club_events': club_events,
        'upcoming_events': upcoming_events[:8],
        'past_events': past_events[:8],
        'activity_reports': reports,
        'club_profile_form': ClubProfileForm(instance=managed_club) if managed_club else None,
        'event_form': EventForm(),
        'new_members_today': new_members_today,
        'total_members': members.count(),
        'total_events': club_events.count(),
        'upcoming_events_count': upcoming_events.count(),
        'total_participants': total_participants,
        'approved_reports': past_events.count(),
        'past_events_count': past_events.count(),
        'sidebar_identity_name': managed_club.name if managed_club else 'Gestion club',
        'sidebar_identity_subtitle': 'Gestion',
    }


def _member_context(user):
    """Default member dashboard with clubs, stats, QR code, and recent activity."""

    memberships = Membership.objects.filter(user=user).select_related('club', 'club__category')

    registered_events = EventRegistration.objects.filter(
        user=user, event__date__gte=timezone.now()
    ).select_related('event', 'event__club')[:5]

    club_count = memberships.count()
    event_count = EventRegistration.objects.filter(user=user).count()

    qr_data = f"CLUBIX-{user.id}-{user.student_id or user.username}"
    qr_code = generate_qr_code(qr_data)

    user_clubs = memberships.values_list('club', flat=True)
    upcoming_events = Event.objects.filter(
        club__in=user_clubs, date__gte=timezone.now()
    ).select_related('club')[:5]

    return {
        'memberships': memberships,
        'registered_events': registered_events,
        'club_count': club_count,
        'event_count': event_count,
        'qr_code': qr_code,
        'qr_data': qr_data,
        'upcoming_events': upcoming_events,
    }


@login_required
def update_club_profile(request):
    if request.method != 'POST':
        return redirect('dashboard:index')

    if not _user_can_manage_club(request.user):
        messages.error(request, 'Vous n avez pas la permission de modifier ce profil.')
        return redirect('dashboard:index')

    club = _get_managed_club(request.user)
    if not club:
        messages.error(request, 'Aucun club associe a votre compte.')
        return redirect('dashboard:index')

    form = ClubProfileForm(request.POST, request.FILES, instance=club)
    if form.is_valid():
        form.save()
        messages.success(request, 'Le profil du club a ete mis a jour.')
    else:
        messages.error(request, 'Verifiez les champs du profil.')
    return redirect('dashboard:index')


@login_required
def create_event(request):
    if request.method != 'POST':
        return redirect('dashboard:index')

    if not _user_can_manage_club(request.user):
        messages.error(request, 'Vous n avez pas les droits pour creer un evenement.')
        return redirect('dashboard:index')

    club = _get_managed_club(request.user)
    if not club:
        messages.error(request, 'Vous devez associer un club pour creer des evenements.')
        return redirect('dashboard:index')

    form = EventForm(request.POST, request.FILES)
    if form.is_valid():
        event = form.save(commit=False)
        event.club = club
        event.save()
        messages.success(request, 'Evenement cree avec succes.')
    else:
        messages.error(request, 'Le formulaire contient des erreurs.')
    return redirect('dashboard:index')


@login_required
def edit_event(request, pk):
    if not _user_can_manage_club(request.user):
        messages.error(request, 'Vous ne pouvez pas modifier cet evenement.')
        return redirect('dashboard:index')

    club = _get_managed_club(request.user)
    if not club:
        messages.error(request, 'Vous devez associer un club pour modifier ses evenements.')
        return redirect('dashboard:index')

    event = get_object_or_404(Event, pk=pk, club=club)

    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, 'Evenement mis a jour.')
            return redirect('dashboard:index')
    else:
        form = EventForm(instance=event)

    return render(request, 'dashboard/event_form.html', {
        'form': form,
        'event': event,
    })


@login_required
@require_POST
def delete_event(request, pk):
    if not _user_can_manage_club(request.user):
        messages.error(request, 'Vous ne pouvez pas supprimer cet evenement.')
        return redirect('dashboard:index')

    club = _get_managed_club(request.user)
    if not club:
        messages.error(request, 'Aucun club associe a votre compte.')
        return redirect('dashboard:index')

    event = get_object_or_404(Event, pk=pk, club=club)
    event.delete()
    messages.success(request, 'Evenement supprime.')
    return redirect('dashboard:index')
