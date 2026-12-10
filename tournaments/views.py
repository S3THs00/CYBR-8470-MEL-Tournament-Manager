
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.shortcuts import get_object_or_404, redirect, render

from .models import Tournament, Registration


# Display all tournaments, ordered by their starting date.
def tournament_list(request):

    # Retrieve tournaments from the SQLite database.
    tournaments = Tournament.objects.order_by('start_time')

    # Identify tournaments the current player has preregistered for.
    # Anonymous visitors do not have player-specific registrations.
    registered_tournament_ids = set()

    if request.user.is_authenticated:
        registered_tournament_ids = set(
            Registration.objects.filter(
                player=request.user
            ).values_list(
                'tournament_id',
                flat=True
            )
        )

    # Make tournament data and registration status available to the page.
    # Each tournament now calculates its own can_register and is_full
    # properties using the rules defined in models.py.
    context = {
        'tournaments': tournaments,
        'registered_tournament_ids': registered_tournament_ids,
    }

    return render(
        request,
        'tournaments/tournament_list.html',
        context
    )


# Allow authenticated players to preregister for a tournament.
@login_required
def register_for_tournament(request, tournament_id):

    # Only accept form submissions using POST.
    if request.method != 'POST':
        return redirect('tournament_list')

    # Retrieve the requested tournament or return a 404 error.
    tournament = get_object_or_404(Tournament, id=tournament_id)

    # Reject registration when the tournament is full.
    if tournament.is_full:
        messages.error(
            request,
            'This tournament is full. Registration is closed.'
        )
        return redirect('tournament_list')

    # Reject registration for past or manually closed tournaments.
    if not tournament.can_register:
        messages.error(
            request,
            'Registration is closed for this tournament.'
        )
        return redirect('tournament_list')

    # Create a registration only if this player has not registered already.
    registration, created = Registration.objects.get_or_create(
        tournament=tournament,
        player=request.user
    )

    # Display feedback based on whether registration was created.
    if created:
        messages.success(
            request,
            'Preregistration successful! Your tournament spot is not guaranteed until check-in and payment are confirmed.'
        )
    else:
        messages.info(
            request,
            'You are already preregistered for this tournament.'
        )

    # Return the player to the tournament listing.
    return redirect('tournament_list')


# Allow new players to create a MEL Tournament Manager account.
def signup(request):

    # Process the submitted registration form.
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        # Validate the username and both password fields.
        if form.is_valid():

            # Save the new user account to the database.
            user = form.save()

            # Automatically log in the newly registered player.
            login(request, user)

            # Confirm successful account creation.
            messages.success(
                request,
                'Your account has been created successfully!'
            )

            # Send the player to the tournament listing.
            return redirect('tournament_list')

    else:
        # Display an empty signup form.
        form = UserCreationForm()

    # Display the signup form and any validation errors.
    return render(
        request,
        'registration/signup.html',
        {'form': form}
    )
