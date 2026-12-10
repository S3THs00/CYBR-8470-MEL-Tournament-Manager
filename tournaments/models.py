
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


# Stores information about each MEL tournament.
class Tournament(models.Model):

    # The name displayed to players.
    name = models.CharField(max_length=100)

    # Date and time when the tournament begins.
    start_time = models.DateTimeField()

    # Physical location hosting the tournament.
    location = models.CharField(max_length=200)

    # Maximum number of confirmed tournament participants.
    max_players = models.PositiveIntegerField(default=16)

    # Allows organizers to manually open or close registration.
    registration_open = models.BooleanField(default=True)

    # Count only players who have both checked in and paid.
    @property
    def confirmed_player_count(self):
        return self.registrations.filter(
            checked_in=True,
            payment_confirmed=True
        ).count()

    # Determine whether the tournament has reached capacity.
    @property
    def is_full(self):
        return self.confirmed_player_count >= self.max_players

    # Registration is available only for future tournaments
    # that are manually open and have available capacity.
    @property
    def can_register(self):
        return (
            self.registration_open
            and self.start_time > timezone.now()
            and not self.is_full
        )

    # Display a readable tournament name in Django Admin.
    def __str__(self):
        return self.name


# Stores a player's preregistration for a tournament.
class Registration(models.Model):

    # Connect each registration to an existing tournament.
    tournament = models.ForeignKey(
        Tournament,
        on_delete=models.CASCADE,
        related_name='registrations'
    )

    # Connect the registration to a Django user account.
    player = models.ForeignKey(
        'auth.User',
        on_delete=models.CASCADE,
        related_name='tournament_registrations'
    )

    # Record when the player preregistered.
    registered_at = models.DateTimeField(auto_now_add=True)

    # Organizers manually confirm check-in and payment.
    checked_in = models.BooleanField(default=False)
    payment_confirmed = models.BooleanField(default=False)

    # Validate that confirming a player will not exceed capacity.
    def clean(self):
        super().clean()

        # Unconfirmed registrations do not occupy tournament spots.
        if not (self.checked_in and self.payment_confirmed):
            return

        # Exclude this registration from the confirmed-player count
        # so existing confirmed registrations can still be edited.
        confirmed_registrations = Registration.objects.filter(
            tournament=self.tournament,
            checked_in=True,
            payment_confirmed=True
        ).exclude(pk=self.pk)

        # Prevent confirming additional players when capacity is reached.
        if confirmed_registrations.count() >= self.tournament.max_players:
            raise ValidationError(
                'This tournament is full. No additional players '
                'can be confirmed until a spot becomes available.'
            )

    # Validate capacity before saving, while preserving the database's
    # existing responsibility for enforcing unique registrations.
    def save(self, *args, **kwargs):

        # Run custom capacity validation without running Django's
        # uniqueness and database-constraint validation beforehand.
        # The existing database constraint will still reject duplicates
        # with IntegrityError, preserving our original test behavior.
        self.full_clean(
            validate_unique=False,
            validate_constraints=False
        )

        return super().save(*args, **kwargs)

    # Prevent the same account from registering twice.
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['tournament', 'player'],
                name='unique_tournament_player'
            )
        ]

    # Display readable registration information in Django Admin.
    def __str__(self):
        return f"{self.player.username} - {self.tournament.name}"
