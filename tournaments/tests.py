
"""
CYBR-8470 Milestone 2
Midwest Esports League Tournament Manager

Automated tests for:
- Tournament creation and database records
- Player account creation and authentication
- Tournament listings
- Successful preregistration
- Duplicate registration prevention
- Closed tournament registration
- Unauthorized registration attempts
- GET requests to registration endpoints
- Django Admin access controls
- Manual payment and check-in management

Run using:
    python manage.py test tournaments -v 2

Django creates a temporary test database, leaving the
application's existing SQLite database unchanged.
"""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Registration, Tournament


# Use Django's configured user model.
User = get_user_model()


# ============================================================
# 1. TOURNAMENT MODEL TESTS
# ============================================================

class TournamentModelTests(TestCase):
    """Verify tournament records and database constraints."""

    def test_create_tournament(self):
        """A valid tournament can be saved to the database."""

        tournament = Tournament.objects.create(
            name="MEL Test Tournament",
            start_time=timezone.now() + timedelta(days=7),
            location="Omaha, Nebraska",
            max_players=16,
            registration_open=True,
        )

        self.assertEqual(tournament.name, "MEL Test Tournament")
        self.assertEqual(tournament.location, "Omaha, Nebraska")
        self.assertEqual(tournament.max_players, 16)
        self.assertTrue(tournament.registration_open)
        self.assertEqual(Tournament.objects.count(), 1)

    def test_tournament_string_representation(self):
        """Tournament records display a readable name."""

        tournament = Tournament.objects.create(
            name="MEL Championship",
            start_time=timezone.now() + timedelta(days=7),
            location="Omaha",
            max_players=16,
        )

        self.assertEqual(str(tournament), "MEL Championship")

    def test_default_registration_is_open(self):
        """New tournaments default to open registration."""

        tournament = Tournament.objects.create(
            name="Default Settings Tournament",
            start_time=timezone.now() + timedelta(days=7),
            location="Omaha",
        )

        self.assertTrue(tournament.registration_open)
        self.assertEqual(tournament.max_players, 16)


# ============================================================
# 2. PLAYER ACCOUNT AND AUTHENTICATION TESTS
# ============================================================

class PlayerAuthenticationTests(TestCase):
    """Verify account creation, login, and authentication."""

    def test_signup_page_loads(self):
        """Visitors can access the player signup page."""

        response = self.client.get(
            reverse("signup")
        )

        self.assertEqual(response.status_code, 200)

    def test_valid_player_signup(self):
        """Valid signup data creates a player account."""

        response = self.client.post(
            reverse("signup"),
            {
                "username": "newmelplayer",
                "password1": "SecureTestPassword8470!",
                "password2": "SecureTestPassword8470!",
            },
        )

        # Verify the account was created.
        self.assertTrue(
            User.objects.filter(username="newmelplayer").exists()
        )

        # Verify the player was redirected after signup.
        self.assertEqual(response.status_code, 302)

        # Verify the newly created player is authenticated.
        self.assertEqual(
            str(self.client.session["_auth_user_id"]),
            str(User.objects.get(username="newmelplayer").pk),
        )

    def test_signup_rejects_mismatched_passwords(self):
        """Signup rejects passwords that do not match."""

        response = self.client.post(
            reverse("signup"),
            {
                "username": "invalidplayer",
                "password1": "SecureTestPassword8470!",
                "password2": "DifferentTestPassword8470!",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            User.objects.filter(username="invalidplayer").exists()
        )

    def test_signup_rejects_duplicate_username(self):
        """Two accounts cannot share the same username."""

        User.objects.create_user(
            username="existingplayer",
            password="SecureTestPassword8470!",
        )

        response = self.client.post(
            reverse("signup"),
            {
                "username": "existingplayer",
                "password1": "AnotherSecurePassword8470!",
                "password2": "AnotherSecurePassword8470!",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            User.objects.filter(username="existingplayer").count(),
            1,
        )

    def test_valid_player_login(self):
        """A player can authenticate with valid credentials."""

        User.objects.create_user(
            username="melplayer",
            password="SecureTestPassword8470!",
        )

        login_successful = self.client.login(
            username="melplayer",
            password="SecureTestPassword8470!",
        )

        self.assertTrue(login_successful)

    def test_invalid_player_login(self):
        """An incorrect password must not authenticate a player."""

        User.objects.create_user(
            username="melplayer",
            password="SecureTestPassword8470!",
        )

        login_successful = self.client.login(
            username="melplayer",
            password="IncorrectPassword!",
        )

        self.assertFalse(login_successful)


# ============================================================
# 3. TOURNAMENT LISTING TESTS
# ============================================================

class TournamentListingTests(TestCase):
    """Verify tournament information is accessible to players."""

    def setUp(self):
        """Create a sample tournament for listing tests."""

        self.tournament = Tournament.objects.create(
            name="MEL Listing Test",
            start_time=timezone.now() + timedelta(days=7),
            location="Omaha, Nebraska",
            max_players=16,
            registration_open=True,
        )

    def test_tournament_list_loads(self):
        """The tournament listing page loads successfully."""

        response = self.client.get(
            reverse("tournament_list")
        )

        self.assertEqual(response.status_code, 200)

    def test_tournament_appears_in_listing(self):
        """Created tournaments appear on the listing page."""

        response = self.client.get(
            reverse("tournament_list")
        )

        self.assertContains(
            response,
            "MEL Listing Test",
        )

    def test_tournaments_ordered_by_start_time(self):
        """Tournaments are displayed in chronological order."""

        earlier_tournament = Tournament.objects.create(
            name="Earlier Tournament",
            start_time=timezone.now() + timedelta(days=1),
            location="Omaha",
            max_players=16,
        )

        response = self.client.get(
            reverse("tournament_list")
        )

        tournaments = list(
            response.context["tournaments"]
        )

        self.assertEqual(
            tournaments[0],
            earlier_tournament,
        )


# ============================================================
# 4. TOURNAMENT REGISTRATION TESTS
# ============================================================

class TournamentRegistrationTests(TestCase):
    """Verify legitimate and unauthorized registration behavior."""

    def setUp(self):
        """Create a player and tournament before each test."""

        self.player = User.objects.create_user(
            username="testplayer",
            password="SecureTestPassword8470!",
        )

        self.tournament = Tournament.objects.create(
            name="MEL Registration Test",
            start_time=timezone.now() + timedelta(days=7),
            location="Omaha, Nebraska",
            max_players=16,
            registration_open=True,
        )

        self.registration_url = reverse(
            "register_for_tournament",
            args=[self.tournament.id],
        )

    def test_authenticated_player_can_register(self):
        """Logged-in players can preregister successfully."""

        self.client.force_login(self.player)

        response = self.client.post(
            self.registration_url
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            Registration.objects.filter(
                tournament=self.tournament,
                player=self.player,
            ).exists()
        )

    def test_anonymous_player_cannot_register(self):
        """Unauthenticated visitors cannot preregister."""

        response = self.client.post(
            self.registration_url
        )

        self.assertEqual(response.status_code, 302)

        self.assertIn(
            "/accounts/login/",
            response.url,
        )

        self.assertEqual(
            Registration.objects.count(),
            0,
        )

    def test_duplicate_registration_prevented(self):
        """A player cannot register twice for the same tournament."""

        self.client.force_login(self.player)

        self.client.post(self.registration_url)
        self.client.post(self.registration_url)

        self.assertEqual(
            Registration.objects.filter(
                tournament=self.tournament,
                player=self.player,
            ).count(),
            1,
        )

    def test_closed_tournament_rejects_registration(self):
        """Players cannot register when registration is closed."""

        self.tournament.registration_open = False
        self.tournament.save()

        self.client.force_login(self.player)

        response = self.client.post(
            self.registration_url
        )

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            Registration.objects.count(),
            0,
        )

    def test_get_request_does_not_register_player(self):
        """Registration must not be created by a GET request."""

        self.client.force_login(self.player)

        response = self.client.get(
            self.registration_url
        )

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            Registration.objects.count(),
            0,
        )

    def test_nonexistent_tournament_returns_404(self):
        """Registration for an invalid tournament is rejected."""

        self.client.force_login(self.player)

        response = self.client.post(
            reverse(
                "register_for_tournament",
                args=[999999],
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertEqual(
            Registration.objects.count(),
            0,
        )

    def test_registration_defaults_to_unconfirmed(self):
        """Preregistration must not automatically confirm a spot."""

        self.client.force_login(self.player)

        self.client.post(self.registration_url)

        registration = Registration.objects.get(
            tournament=self.tournament,
            player=self.player,
        )

        self.assertFalse(registration.checked_in)
        self.assertFalse(registration.payment_confirmed)

    def test_player_identity_cannot_be_spoofed(self):
        """Submitted player IDs must not override the logged-in user."""

        other_player = User.objects.create_user(
            username="otherplayer",
            password="SecureTestPassword8470!",
        )

        self.client.force_login(self.player)

        # Attempt to supply another player's ID in the POST data.
        self.client.post(
            self.registration_url,
            {
                "player": other_player.id,
            },
        )

        # Registration must belong to the authenticated user.
        self.assertTrue(
            Registration.objects.filter(
                player=self.player,
                tournament=self.tournament,
            ).exists()
        )

        self.assertFalse(
            Registration.objects.filter(
                player=other_player,
                tournament=self.tournament,
            ).exists()
        )


# ============================================================
# 5. ADMINISTRATIVE AUTHORIZATION TESTS
# ============================================================

class AdministratorAuthorizationTests(TestCase):
    """Verify Django Admin permissions protect organizer operations."""

    def setUp(self):
        """Create ordinary and administrative accounts."""

        self.player = User.objects.create_user(
            username="regularplayer",
            password="SecureTestPassword8470!",
        )

        self.admin_user = User.objects.create_superuser(
            username="meladmin",
            email="admin@example.com",
            password="SecureTestPassword8470!",
        )

        self.tournament = Tournament.objects.create(
            name="MEL Admin Test",
            start_time=timezone.now() + timedelta(days=7),
            location="Omaha",
            max_players=16,
        )

        self.registration = Registration.objects.create(
            tournament=self.tournament,
            player=self.player,
        )

    def test_anonymous_user_cannot_access_admin(self):
        """Anonymous visitors cannot access Django Admin."""

        response = self.client.get(
            reverse("admin:index")
        )

        self.assertEqual(response.status_code, 302)

    def test_regular_player_cannot_access_admin(self):
        """Ordinary players cannot access the admin dashboard."""

        self.client.force_login(self.player)

        response = self.client.get(
            reverse("admin:index")
        )

        self.assertEqual(response.status_code, 302)

    def test_superuser_can_access_admin(self):
        """Authorized administrators can access Django Admin."""

        self.client.force_login(self.admin_user)

        response = self.client.get(
            reverse("admin:index")
        )

        self.assertEqual(response.status_code, 200)

    def test_regular_player_cannot_change_registration(self):
        """Ordinary players cannot modify registration records in Admin."""

        self.client.force_login(self.player)

        response = self.client.post(
            reverse(
                "admin:tournaments_registration_change",
                args=[self.registration.id],
            ),
            {
                "tournament": self.tournament.id,
                "player": self.player.id,
                "checked_in": "on",
                "payment_confirmed": "on",
                "_save": "Save",
            },
        )

        # A non-staff user should be redirected away from Admin.
        self.assertEqual(response.status_code, 302)

        # Refresh the record to verify no changes were saved.
        self.registration.refresh_from_db()

        self.assertFalse(self.registration.checked_in)
        self.assertFalse(self.registration.payment_confirmed)

    def test_superuser_can_confirm_registration(self):
        """Administrators can manually confirm check-in and payment."""

        self.client.force_login(self.admin_user)

        response = self.client.post(
            reverse(
                "admin:tournaments_registration_change",
                args=[self.registration.id],
            ),
            {
                "tournament": self.tournament.id,
                "player": self.player.id,
                "checked_in": "on",
                "payment_confirmed": "on",
                "_save": "Save",
            },
        )

        self.assertEqual(response.status_code, 302)

        # Verify the administrator's changes were saved.
        self.registration.refresh_from_db()

        self.assertTrue(self.registration.checked_in)
        self.assertTrue(self.registration.payment_confirmed)


# ============================================================
# 6. REGISTRATION DATABASE CONSTRAINT TESTS
# ============================================================

class RegistrationConstraintTests(TestCase):
    """Verify database-level registration safeguards."""

    def setUp(self):
        """Create sample records for constraint tests."""

        self.player = User.objects.create_user(
            username="constraintplayer",
            password="SecureTestPassword8470!",
        )

        self.tournament = Tournament.objects.create(
            name="MEL Constraint Test",
            start_time=timezone.now() + timedelta(days=7),
            location="Omaha",
            max_players=16,
        )

    def test_registration_string_representation(self):
        """Registration records display readable information."""

        registration = Registration.objects.create(
            tournament=self.tournament,
            player=self.player,
        )

        self.assertEqual(
            str(registration),
            "constraintplayer - MEL Constraint Test",
        )

    def test_duplicate_registration_database_constraint(self):
        """The database must reject duplicate player registrations."""

        from django.db import IntegrityError, transaction

        Registration.objects.create(
            tournament=self.tournament,
            player=self.player,
        )

        # Use an atomic block so the expected database error
        # does not break the rest of the test transaction.
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Registration.objects.create(
                    tournament=self.tournament,
                    player=self.player,
                )

        self.assertEqual(
            Registration.objects.count(),
            1,
        )

    def test_registration_timestamp_created(self):
        """Registration timestamps are automatically recorded."""

        registration = Registration.objects.create(
            tournament=self.tournament,
            player=self.player,
        )

        self.assertIsNotNone(
            registration.registered_at
        )

# ============================================================
# 7. TOURNAMENT CAPACITY AND AUTOMATIC CLOSURE TESTS
# ============================================================

class TournamentCapacityTests(TestCase):
    """Verify confirmed-player capacity and registration availability."""

    def setUp(self):
        # A small capacity makes it easy to test the full-tournament boundary.
        self.tournament = Tournament.objects.create(
            name="MEL Capacity Test",
            start_time=timezone.now() + timedelta(days=7),
            location="Omaha, Nebraska",
            max_players=2,
            registration_open=True,
        )
        self.players = [
            User.objects.create_user(
                username=f"capacityplayer{number}",
                password="SecureTestPassword8470!",
            )
            for number in range(1, 4)
        ]

    def create_registration(self, player, checked_in=False, payment_confirmed=False):
        # Only a player with both flags set occupies a confirmed spot.
        return Registration.objects.create(
            tournament=self.tournament,
            player=player,
            checked_in=checked_in,
            payment_confirmed=payment_confirmed,
        )

    def test_preregistrations_can_exceed_confirmed_capacity(self):
        """Unconfirmed preregistrations do not use confirmed spots."""
        for player in self.players:
            self.create_registration(player)

        self.assertEqual(self.tournament.registrations.count(), 3)
        self.assertEqual(self.tournament.confirmed_player_count, 0)
        self.assertFalse(self.tournament.is_full)
        self.assertTrue(self.tournament.can_register)

    def test_only_checked_in_and_paid_players_count(self):
        """One confirmation flag alone must not occupy a spot."""
        self.create_registration(self.players[0], checked_in=True)
        self.create_registration(self.players[1], payment_confirmed=True)

        self.assertEqual(self.tournament.confirmed_player_count, 0)
        self.assertFalse(self.tournament.is_full)

    def test_full_tournament_displays_closed_status(self):
        """The player page labels a full tournament and hides preregistration."""
        self.create_registration(self.players[0], True, True)
        self.create_registration(self.players[1], True, True)

        self.client.force_login(self.players[2])
        response = self.client.get(reverse("tournament_list"))

        self.assertEqual(self.tournament.confirmed_player_count, 2)
        self.assertTrue(self.tournament.is_full)
        self.assertFalse(self.tournament.can_register)
        self.assertContains(response, "Tournament Full")
        self.assertNotContains(response, "Preregister</button>", html=False)

    def test_full_tournament_rejects_direct_preregistration(self):
        """Posting directly cannot bypass a full-tournament restriction."""
        self.create_registration(self.players[0], True, True)
        self.create_registration(self.players[1], True, True)

        self.client.force_login(self.players[2])
        response = self.client.post(
            reverse("register_for_tournament", args=[self.tournament.pk])
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Registration.objects.filter(
                tournament=self.tournament, player=self.players[2]
            ).exists()
        )

    def test_model_rejects_confirmation_over_capacity(self):
        """Model validation rejects a third confirmed player."""
        from django.core.exceptions import ValidationError

        self.create_registration(self.players[0], True, True)
        self.create_registration(self.players[1], True, True)
        third_registration = self.create_registration(self.players[2])
        third_registration.checked_in = True
        third_registration.payment_confirmed = True

        with self.assertRaises(ValidationError):
            third_registration.save()

        third_registration.refresh_from_db()
        self.assertFalse(third_registration.checked_in)
        self.assertFalse(third_registration.payment_confirmed)
        self.assertEqual(self.tournament.confirmed_player_count, 2)

    def test_removing_confirmation_reopens_available_spot(self):
        """A canceled confirmation frees capacity without changing admin settings."""
        first = self.create_registration(self.players[0], True, True)
        self.create_registration(self.players[1], True, True)
        self.assertTrue(self.tournament.is_full)

        first.payment_confirmed = False
        first.save()

        self.assertEqual(self.tournament.confirmed_player_count, 1)
        self.assertFalse(self.tournament.is_full)
        self.assertTrue(self.tournament.can_register)

    def test_past_tournament_rejects_preregistration(self):
        """A past tournament closes even when registration_open is True."""
        self.tournament.start_time = timezone.now() - timedelta(days=1)
        self.tournament.save()

        self.assertFalse(self.tournament.can_register)
        self.client.force_login(self.players[0])
        response = self.client.post(
            reverse("register_for_tournament", args=[self.tournament.pk])
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Registration.objects.count(), 0)
