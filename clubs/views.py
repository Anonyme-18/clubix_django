from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from activities.models import Event
from accounts.models import User
from .forms import ClubCreateForm
from .models import Club, ClubCategory, Membership


def _visible_clubs_for_user(user):
    if user.is_authenticated and (getattr(user, 'is_school_admin', False) or user.is_staff or user.is_superuser):
        return Club.objects.select_related('category').all()
    return Club.objects.select_related('category').filter(status=Club.STATUS_APPROVED)


def home(request):
    """Landing page: latest approved clubs + upcoming events."""
    categories = ClubCategory.objects.all()
    latest_clubs = Club.objects.select_related('category').filter(status=Club.STATUS_APPROVED)[:6]
    upcoming_events = Event.objects.filter(
        date__gte=timezone.now(),
        club__status=Club.STATUS_APPROVED,
    ).select_related('club')[:6]

    return render(request, 'clubs/home.html', {
        'categories': categories,
        'latest_clubs': latest_clubs,
        'upcoming_events': upcoming_events,
    })


def club_list(request):
    """All clubs list (approved for public, full list for school admins)."""
    clubs = _visible_clubs_for_user(request.user)
    categories = ClubCategory.objects.all()
    query = request.GET.get('q', '').strip()
    category_filter = request.GET.get('category', '').strip()

    if query:
        clubs = clubs.filter(name__icontains=query)

    if category_filter and category_filter != 'all':
        clubs = clubs.filter(category__id=category_filter)

    return render(request, 'clubs/club_list.html', {
        'clubs': clubs,
        'categories': categories,
        'query': query,
        'category_filter': category_filter or 'all',
    })


def club_detail(request, pk):
    """Single club detail page."""
    club = get_object_or_404(Club.objects.select_related('category', 'created_by'), pk=pk)

    can_access_unapproved = (
        request.user.is_authenticated and (
            getattr(request.user, 'is_school_admin', False)
            or request.user.is_staff
            or request.user.is_superuser
            or club.created_by_id == request.user.id
        )
    )
    if club.status != Club.STATUS_APPROVED and not can_access_unapproved:
        messages.warning(request, "Ce club n'est pas encore valide par l'administration.")
        return redirect('clubs:list')

    members = club.memberships.select_related('user').all()
    events = club.events.filter(date__gte=timezone.now())[:5]
    is_member = False
    if request.user.is_authenticated:
        is_member = club.memberships.filter(user=request.user).exists()

    return render(request, 'clubs/club_detail.html', {
        'club': club,
        'members': members,
        'events': events,
        'is_member': is_member,
    })


@login_required
def create_club(request):
    """Any authenticated user can submit a club for admin validation."""
    if request.method == 'POST':
        form = ClubCreateForm(request.POST, request.FILES)
        if form.is_valid():
            club = form.save(commit=False)
            club.created_by = request.user
            club.status = Club.STATUS_PENDING
            club.save()

            if request.user.role == 'member':
                User.objects.filter(pk=request.user.pk).update(role='club_manager')

            messages.success(
                request,
                "Votre club a ete soumis. Il sera visible apres validation de l'administration."
            )
            return redirect('clubs:list')
        messages.error(request, "Veuillez corriger les erreurs du formulaire.")
    else:
        form = ClubCreateForm()

    return render(request, 'clubs/create_club.html', {'form': form})


@login_required
def join_club(request, pk):
    """Join an approved club."""
    club = get_object_or_404(Club, pk=pk, status=Club.STATUS_APPROVED)

    if Membership.objects.filter(user=request.user, club=club).exists():
        messages.warning(request, f'Vous etes deja membre de {club.name}.')
    else:
        Membership.objects.create(user=request.user, club=club)
        messages.success(request, f'Vous avez rejoint {club.name} !')

    return redirect('clubs:detail', pk=pk)
