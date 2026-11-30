from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import FantasyTeam, League, Player, Roster, Matchup, Transaction
from .forms import FantasyTeamForm, MatchupForm, MatchupScoreForm, PlayerForm, RegisterForm


class HomePageTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)


class AuthenticationTests(TestCase):
    def test_register_page_loads(self):
        response = self.client.get(reverse("register"))
        self.assertEqual(response.status_code, 200)

    def test_login_page_loads(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)

class PlayerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="playeruser",
            password="testpass123",
        )

        self.player = Player.objects.create(
            name="Josh Allen",
            position="QB",
            nfl_team="BUF",
            fantasy_points=24.50,
            available=True,
        )

    def test_player_list_loads(self):
        response = self.client.get(reverse("player_list"))
        self.assertEqual(response.status_code, 200)

    def test_player_detail_loads(self):
        response = self.client.get(
            reverse(
                "player_detail",
                args=[self.player.id],
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_logged_in_user_can_create_player(self):
        self.client.login(
            username="playeruser",
            password="testpass123",
        )

        response = self.client.post(
            reverse("player_create"),
            {
                "name": "Saquon Barkley",
                "position": "RB",
                "nfl_team": "PHI",
                "fantasy_points": "20.00",
                "available": True,
            },
        )

        self.assertEqual(Player.objects.count(), 2)
        self.assertEqual(response.status_code, 302)

    def test_invalid_player_form_does_not_create_player(self):
        self.client.login(
            username="playeruser",
            password="testpass123",
        )

        response = self.client.post(
            reverse("player_create"),
            {
                "name": "A",
                "position": "QB",
                "nfl_team": "TOOLONG",
                "fantasy_points": "-5.00",
                "available": True,
            },
        )

        self.assertEqual(
            Player.objects.count(),
            1,
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertContains(
            response,
            "Player name must be at least 2 characters long.",
        )

    def test_logged_in_user_can_edit_player(self):
        self.client.login(
            username="playeruser",
            password="testpass123",
        )

        response = self.client.post(
            reverse(
                "player_edit",
                args=[self.player.id],
            ),
            {
                "name": "Josh Allen",
                "position": "QB",
                "nfl_team": "BUF",
                "fantasy_points": "30.00",
                "available": True,
            },
        )

        self.player.refresh_from_db()

        self.assertEqual(
            float(self.player.fantasy_points),
            30.00,
        )

        self.assertEqual(response.status_code, 302)

    def test_logged_in_user_can_delete_player(self):
        self.client.login(
            username="playeruser",
            password="testpass123",
        )

        response = self.client.post(
            reverse(
                "player_delete",
                args=[self.player.id],
            )
        )

        self.assertEqual(Player.objects.count(), 0)
        self.assertEqual(response.status_code, 302)

    def test_search_players_by_name(self):
        response = self.client.get(
            reverse("player_list"),
            {
                "search": "Josh",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Josh Allen")

    def test_filter_players_by_position(self):
        response = self.client.get(
            reverse("player_list"),
            {
                "position": "QB",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Josh Allen")

    def test_filter_players_by_nfl_team(self):
        response = self.client.get(
            reverse("player_list"),
            {
                "nfl_team": "BUF",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Josh Allen")

    def test_filter_players_by_availability(self):
        response = self.client.get(
            reverse("player_list"),
            {
                "availability": "available",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Josh Allen")

    def test_combined_player_filters(self):
        response = self.client.get(
            reverse("player_list"),
            {
                "search": "Josh",
                "position": "QB",
                "nfl_team": "BUF",
                "availability": "available",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Josh Allen")

class MatchupTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="matchupuser",
            password="testpass123",
        )

        self.league = League.objects.create(
            name="Test League",
            season=2026,
            current_week=1,
        )

        self.home_team = FantasyTeam.objects.create(
            league=self.league,
            owner=self.user,
            team_name="Home Team",
            wins=0,
            losses=0,
            fantasy_points=0,
        )

        self.away_team = FantasyTeam.objects.create(
            league=self.league,
            owner=self.user,
            team_name="Away Team",
            wins=0,
            losses=0,
            fantasy_points=0,
        )

        self.matchup = Matchup.objects.create(
            week=1,
            home_team=self.home_team,
            away_team=self.away_team,
            home_score=0,
            away_score=0,
            completed=False,
        )

    def test_matchup_list_loads(self):
        response = self.client.get(
            reverse("matchup_list")
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertContains(
            response,
            "Home Team",
        )

        self.assertContains(
            response,
            "Away Team",
        )

    def test_logged_in_user_can_create_matchup(self):
        self.client.login(
            username="matchupuser",
            password="testpass123",
        )

        response = self.client.post(
            reverse("matchup_create"),
            {
                "week": 2,
                "home_team": self.home_team.id,
                "away_team": self.away_team.id,
            },
        )

        self.assertEqual(
            Matchup.objects.count(),
            2,
        )

        self.assertEqual(
            response.status_code,
            302,
        )

    def test_team_cannot_play_itself(self):
        self.client.login(
            username="matchupuser",
            password="testpass123",
        )

        response = self.client.post(
            reverse("matchup_create"),
            {
                "week": 2,
                "home_team": self.home_team.id,
                "away_team": self.home_team.id,
            },
        )

        self.assertEqual(
            Matchup.objects.count(),
            1,
        )

        self.assertEqual(
            response.status_code,
            200,
        )

    def test_score_can_be_entered(self):
        self.client.login(
            username="matchupuser",
            password="testpass123",
        )

        response = self.client.post(
            reverse(
                "matchup_score_edit",
                args=[self.matchup.id],
            ),
            {
                "home_score": "120.50",
                "away_score": "100.25",
                "completed": True,
            },
        )

        self.matchup.refresh_from_db()

        self.assertEqual(
            float(self.matchup.home_score),
            120.50,
        )

        self.assertEqual(
            float(self.matchup.away_score),
            100.25,
        )

        self.assertTrue(
            self.matchup.completed
        )

        self.assertEqual(
            response.status_code,
            302,
        )

    def test_completed_matchup_updates_wins_and_losses(self):
        self.client.login(
            username="matchupuser",
            password="testpass123",
        )

        self.client.post(
            reverse(
                "matchup_score_edit",
                args=[self.matchup.id],
            ),
            {
                "home_score": "120.00",
                "away_score": "100.00",
                "completed": True,
            },
        )

        self.home_team.refresh_from_db()
        self.away_team.refresh_from_db()

        self.assertEqual(
            self.home_team.wins,
            1,
        )

        self.assertEqual(
            self.away_team.losses,
            1,
        )

    def test_completed_matchup_updates_fantasy_points(self):
        self.client.login(
            username="matchupuser",
            password="testpass123",
        )

        self.client.post(
            reverse(
                "matchup_score_edit",
                args=[self.matchup.id],
            ),
            {
                "home_score": "125.00",
                "away_score": "110.00",
                "completed": True,
            },
        )

        self.home_team.refresh_from_db()
        self.away_team.refresh_from_db()

        self.assertEqual(
            float(self.home_team.fantasy_points),
            125.00,
        )

        self.assertEqual(
            float(self.away_team.fantasy_points),
            110.00,
        )

    def test_updating_completed_matchup_does_not_double_count(self):
        self.client.login(
            username="matchupuser",
            password="testpass123",
        )

        self.client.post(
            reverse(
                "matchup_score_edit",
                args=[self.matchup.id],
            ),
            {
                "home_score": "120.00",
                "away_score": "100.00",
                "completed": True,
            },
        )

        self.client.post(
            reverse(
                "matchup_score_edit",
                args=[self.matchup.id],
            ),
            {
                "home_score": "125.00",
                "away_score": "105.00",
                "completed": True,
            },
        )

        self.home_team.refresh_from_db()
        self.away_team.refresh_from_db()

        self.assertEqual(
            self.home_team.wins,
            1,
        )

        self.assertEqual(
            self.away_team.losses,
            1,
        )

        self.assertEqual(
            float(self.home_team.fantasy_points),
            125.00,
        )

        self.assertEqual(
            float(self.away_team.fantasy_points),
            105.00,
        )

    def test_updating_score_can_change_winner(self):
        self.client.login(
            username="matchupuser",
            password="testpass123",
        )

        # Home team wins first.
        self.client.post(
            reverse(
                "matchup_score_edit",
                args=[self.matchup.id],
            ),
            {
                "home_score": "120.00",
                "away_score": "100.00",
                "completed": True,
            },
        )

        # Change the score so the away team wins.
        self.client.post(
            reverse(
                "matchup_score_edit",
                args=[self.matchup.id],
            ),
            {
                "home_score": "95.00",
                "away_score": "110.00",
                "completed": True,
            },
        )

        self.home_team.refresh_from_db()
        self.away_team.refresh_from_db()

        self.assertEqual(
            self.home_team.wins,
            0,
        )

        self.assertEqual(
            self.home_team.losses,
            1,
        )

        self.assertEqual(
            self.away_team.wins,
            1,
        )

        self.assertEqual(
            self.away_team.losses,
            0,
        )

    def test_standings_page_loads(self):
        response = self.client.get(
            reverse("standings")
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertContains(
            response,
            "Home Team",
        )

        self.assertContains(
            response,
            "Away Team",
        )
    
class RosterTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="rosteruser",
            password="testpass123",
        )

        self.league = League.objects.create(
            name="Test League",
            season=2026,
            current_week=1,
        )

        self.team = FantasyTeam.objects.create(
            league=self.league,
            owner=self.user,
            team_name="Roster Test Team",
        )

        self.player = Player.objects.create(
            name="Test Player",
            position="RB",
            nfl_team="TEST",
            fantasy_points=10.00,
            available=True,
        )

    def test_roster_page_loads_for_owner(self):
        self.client.login(
            username="rosteruser",
            password="testpass123",
        )

        response = self.client.get(
            reverse(
                "team_roster",
                args=[self.team.id],
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_logged_in_user_can_add_player_to_roster(self):
        self.client.login(
            username="rosteruser",
            password="testpass123",
        )

        response = self.client.post(
            reverse(
                "roster_add_player",
                args=[self.team.id],
            ),
            {
                "player_id": self.player.id,
                "roster_position": "BENCH",
            },
        )

        self.assertEqual(Roster.objects.count(), 1)

        self.player.refresh_from_db()
        self.assertFalse(self.player.available)

        self.assertEqual(response.status_code, 302)

    def test_logged_in_user_can_toggle_roster_position(self):
        self.client.login(
            username="rosteruser",
            password="testpass123",
        )

        roster_entry = Roster.objects.create(
            fantasy_team=self.team,
            player=self.player,
            roster_position="BENCH",
        )

        response = self.client.post(
            reverse(
                "roster_toggle_position",
                args=[
                    self.team.id,
                    roster_entry.id,
                ],
            )
        )

        roster_entry.refresh_from_db()

        self.assertEqual(
            roster_entry.roster_position,
            "STARTER",
        )

        self.assertEqual(response.status_code, 302)

    def test_logged_in_user_can_drop_player(self):
        self.client.login(
            username="rosteruser",
            password="testpass123",
        )

        self.player.available = False
        self.player.save()

        roster_entry = Roster.objects.create(
            fantasy_team=self.team,
            player=self.player,
            roster_position="STARTER",
        )

        response = self.client.post(
            reverse(
                "roster_drop_player",
                args=[
                    self.team.id,
                    roster_entry.id,
                ],
            )
        )

        self.assertEqual(Roster.objects.count(), 0)

        self.player.refresh_from_db()
        self.assertTrue(self.player.available)

        self.assertEqual(response.status_code, 302)

    def test_logged_in_user_can_toggle_roster_position(self):
        self.client.login(
            username="rosteruser",
            password="testpass123",
        )

        roster_entry = Roster.objects.create(
            fantasy_team=self.team,
            player=self.player,
            roster_position="BENCH",
        )

        response = self.client.post(
            reverse(
                "roster_toggle_position",
                args=[
                    self.team.id,
                    roster_entry.id,
                ],
            )
        )

        roster_entry.refresh_from_db()

        self.assertEqual(
            roster_entry.roster_position,
            "STARTER",
        )

        self.assertEqual(response.status_code, 302)

    def test_logged_in_user_can_drop_player(self):
        self.client.login(
            username="rosteruser",
            password="testpass123",
        )

        self.player.available = False
        self.player.save()

        roster_entry = Roster.objects.create(
            fantasy_team=self.team,
            player=self.player,
            roster_position="STARTER",
        )

        response = self.client.post(
            reverse(
                "roster_drop_player",
                args=[
                    self.team.id,
                    roster_entry.id,
                ],
            )
        )

        self.assertEqual(Roster.objects.count(), 0)

        self.player.refresh_from_db()
        self.assertTrue(self.player.available)

        self.assertEqual(response.status_code, 302)

class TransactionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="transactionuser",
            password="testpass123",
        )

        self.league = League.objects.create(
            name="Transaction Test League",
            season=2026,
            current_week=1,
        )

        self.team = FantasyTeam.objects.create(
            league=self.league,
            owner=self.user,
            team_name="Transaction Team",
            wins=0,
            losses=0,
            fantasy_points=0,
        )

        self.player= Player.objects.create(
            name="Test Player",
            position="WR",
            nfl_team="SEA",
            fantasy_points=10.00,
            available=True,
        )

    def test_transaction_page_loads(self):
        response = self.client.get(
            reverse("transaction_list")
        )

        self.assertEqual(
            response.status_code,
            200,
        )

    def test_adding_player_creates_add_transaction(self):
        self.client.login(
            username="transactionuser",
            password="testpass123",
        )

        self.client.post(
            reverse(
                "roster_add_player",
                args=[self.team.id],
            ),
            {
                "player_id": self.player.id,
                "roster_position": "BENCH",
            },
        )

        self.assertEqual(
            Transaction.objects.count(),
            1,
        )

        transaction = Transaction.objects.first()

        self.assertEqual(
            transaction.transaction_type,
            "ADD",
        )

        self.assertEqual(
            transaction.player,
            self.player,
        )

        self.assertEqual(
            transaction.fantasy_team,
            self.team,
        )

    def test_dropping_player_creates_drop_transaction(self):
        self.client.login(
            username="transactionuser",
            password="testpass123",
        )

        roster_entry = Roster.objects.create(
            fantasy_team=self.team,
            player=self.player,
            roster_position="BENCH",
        )

        self.player.available = False
        self.player.save()

        self.client.post(
            reverse(
                "roster_drop_player",
                args=[
                    self.team.id,
                    roster_entry.id,
                ],
            )
        )

        self.assertEqual(
            Transaction.objects.count(),
            1,
        )

        transaction = Transaction.objects.first()

        self.assertEqual(
            transaction.transaction_type,
            "DROP",
        )

        self.assertEqual(
            transaction.player,
            self.player,
        )

        self.assertEqual(
            transaction.fantasy_team,
            self.team,
        )

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="modeluser",
            password="testpass123",
        )

        self.league = League.objects.create(
            name="Model Test League",
            season=2026,
            current_week=1,
        )

        self.team = FantasyTeam.objects.create(
            league=self.league,
            owner=self.user,
            team_name="Model Test Team",
        )

        self.player = Player.objects.create(
            name="Josh Allen",
            position="QB",
            nfl_team="BUF",
            fantasy_points=25.00,
            available=True,
        )

    def test_league_is_created(self):
        self.assertEqual(
            self.league.name,
            "Model Test League",
        )

        self.assertEqual(
            self.league.season,
            2026,
        )

    def test_fantasy_team_belongs_to_league_and_owner(self):
        self.assertEqual(
            self.team.league,
            self.league,
        )

        self.assertEqual(
            self.team.owner,
            self.user,
        )

    def test_fantasy_team_defaults(self):
        self.assertEqual(
            self.team.wins,
            0,
        )

        self.assertEqual(
            self.team.losses,
            0,
        )

        self.assertEqual(
            float(self.team.fantasy_points),
            0.00,
        )

    def test_player_is_created(self):
        self.assertEqual(
            self.player.name,
            "Josh Allen",
        )

        self.assertEqual(
            self.player.position,
            "QB",
        )

        self.assertEqual(
            self.player.nfl_team,
            "BUF",
        )

        self.assertTrue(
            self.player.available
        )

    def test_roster_links_team_and_player(self):
        roster = Roster.objects.create(
            fantasy_team=self.team,
            player=self.player,
            roster_position="STARTER",
        )

        self.assertEqual(
            roster.fantasy_team,
            self.team,
        )

        self.assertEqual(
            roster.player,
            self.player,
        )

        self.assertEqual(
            roster.roster_position,
            "STARTER",
        )

    def test_matchup_links_two_teams(self):
        away_team = FantasyTeam.objects.create(
            league=self.league,
            owner=self.user,
            team_name="Away Team",
        )

        matchup = Matchup.objects.create(
            week=1,
            home_team=self.team,
            away_team=away_team,
            home_score=100,
            away_score=90,
            completed=True,
        )

        self.assertEqual(
            matchup.home_team,
            self.team,
        )

        self.assertEqual(
            matchup.away_team,
            away_team,
        )

        self.assertTrue(
            matchup.completed
        )

    def test_transaction_links_team_and_player(self):
        transaction = Transaction.objects.create(
            fantasy_team=self.team,
            player=self.player,
            transaction_type="ADD",
            notes="Test transaction",
        )

        self.assertEqual(
            transaction.fantasy_team,
            self.team,
        )

        self.assertEqual(
            transaction.player,
            self.player,
        )

        self.assertEqual(
            transaction.transaction_type,
            "ADD",
        )

class FormTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="formuser",
            password="testpass123",
        )

        self.league = League.objects.create(
            name="Form Test League",
            season=2026,
            current_week=1,
        )

        self.home_team = FantasyTeam.objects.create(
            league=self.league,
            owner=self.user,
            team_name="Home Team",
        )

        self.away_team = FantasyTeam.objects.create(
            league=self.league,
            owner=self.user,
            team_name="Away Team",
        )

    def test_valid_fantasy_team_form(self):
        form = FantasyTeamForm(
            data={
                "league": self.league.id,
                "team_name": "New Fantasy Team",
            }
        )

        self.assertTrue(
            form.is_valid()
        )

    def test_valid_player_form(self):
        form = PlayerForm(
            data={
                "name": "Lamar Jackson",
                "position": "QB",
                "nfl_team": "BAL",
                "fantasy_points": "22.50",
                "available": True,
            }
        )

        self.assertTrue(
            form.is_valid()
        )

    def test_player_form_rejects_short_name(self):
        form = PlayerForm(
            data={
                "name": "A",
                "position": "QB",
                "nfl_team": "BUF",
                "fantasy_points": "10.00",
                "available": True,
            }
        )

        self.assertFalse(
            form.is_valid()
        )

        self.assertIn(
            "name",
            form.errors,
        )

    def test_player_form_rejects_invalid_nfl_team(self):
        form = PlayerForm(
            data={
                "name": "Josh Allen",
                "position": "QB",
                "nfl_team": "TOOLONG",
                "fantasy_points": "10.00",
                "available": True,
            }
        )

        self.assertFalse(
            form.is_valid()
        )

        self.assertIn(
            "nfl_team",
            form.errors,
        )

    def test_player_form_rejects_negative_points(self):
        form = PlayerForm(
            data={
                "name": "Josh Allen",
                "position": "QB",
                "nfl_team": "BUF",
                "fantasy_points": "-5.00",
                "available": True,
            }
        )

        self.assertFalse(
            form.is_valid()
        )

        self.assertIn(
            "fantasy_points",
            form.errors,
        )

    def test_valid_matchup_form(self):
        form = MatchupForm(
            data={
                "week": 1,
                "home_team": self.home_team.id,
                "away_team": self.away_team.id,
            }
        )

        self.assertTrue(
            form.is_valid()
        )

    def test_matchup_form_rejects_same_team(self):
        form = MatchupForm(
            data={
                "week": 1,
                "home_team": self.home_team.id,
                "away_team": self.home_team.id,
            }
        )

        self.assertFalse(
            form.is_valid()
        )

    def test_valid_matchup_score_form(self):
        form = MatchupScoreForm(
            data={
                "home_score": "120.50",
                "away_score": "105.25",
                "completed": True,
            }
        )

        self.assertTrue(
            form.is_valid()
        )
        
class FantasyTeamTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
        )

        self.league = League.objects.create(
            name="Pick Vick League",
            season=2026,
            current_week=1,
        )

        self.team = FantasyTeam.objects.create(
            league=self.league,
            owner=self.user,
            team_name="Test Team",
        )

    def test_team_list_loads(self):
        response = self.client.get(reverse("team_list"))
        self.assertEqual(response.status_code, 200)

    def test_team_detail_loads(self):
        response = self.client.get(
            reverse("team_detail", args=[self.team.id])
        )
        self.assertEqual(response.status_code, 200)

    def test_logged_in_user_can_create_team(self):
        self.client.login(
            username="testuser",
            password="testpass123",
        )

        response = self.client.post(
            reverse("team_create"),
            {
                "league": self.league.id,
                "team_name": "New Team",
            },
        )

        self.assertEqual(FantasyTeam.objects.count(), 2)
        self.assertEqual(response.status_code, 302)

    def test_logged_in_user_can_edit_team(self):
        self.client.login(
            username="testuser",
            password="testpass123",
        )

        response = self.client.post(
            reverse(
                "team_edit",
                args=[self.team.id],
            ),
            {
                "league": self.league.id,
                "team_name": "Updated Team",
            },
        )

        self.team.refresh_from_db()

        self.assertEqual(
            self.team.team_name,
            "Updated Team",
        )

        self.assertEqual(
            response.status_code,
            302,
        )

    def test_logged_in_user_can_delete_team(self):
        self.client.login(
            username="testuser",
            password="testpass123",
        )

        response = self.client.post(
            reverse(
                "team_delete",
                args=[self.team.id],
            )
        )

        self.assertEqual(
            FantasyTeam.objects.count(),
            0,
        )

        self.assertEqual(
            response.status_code,
            302,
        )

    def test_invalid_team_form_does_not_create_team(self):
        self.client.login(
            username="testuser",
            password="testpass123",
        )

        response = self.client.post(
            reverse("team_create"),
            {
                "league": "",
                "team_name": "",
            },
        )

        self.assertEqual(
            FantasyTeam.objects.count(),
            1,
        )

        self.assertEqual(
            response.status_code,
            200,
        )
class PageVerificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="pageuser",
            password="testpass123",
        )

        self.league = League.objects.create(
            name="Page Test League",
            season=2026,
            current_week=1,
        )

        self.team = FantasyTeam.objects.create(
            league=self.league,
            owner=self.user,
            team_name="Page Test Team",
        )

        self.player = Player.objects.create(
            name="Page Test Player",
            position="QB",
            nfl_team="BUF",
            fantasy_points=20.00,
            available=True,
        )

        self.client.login(
            username="pageuser",
            password="testpass123",
        )

    def test_home_page(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_team_list_page(self):
        response = self.client.get(reverse("team_list"))
        self.assertEqual(response.status_code, 200)

    def test_team_detail_page(self):
        response = self.client.get(
            reverse(
                "team_detail",
                args=[self.team.id],
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_team_roster_page(self):
        response = self.client.get(
            reverse(
                "team_roster",
                args=[self.team.id],
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_player_list_page(self):
        response = self.client.get(reverse("player_list"))
        self.assertEqual(response.status_code, 200)

    def test_player_detail_page(self):
        response = self.client.get(
            reverse(
                "player_detail",
                args=[self.player.id],
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_matchup_list_page(self):
        response = self.client.get(reverse("matchup_list"))
        self.assertEqual(response.status_code, 200)

    def test_standings_page(self):
        response = self.client.get(reverse("standings"))
        self.assertEqual(response.status_code, 200)

    def test_transactions_page(self):
        response = self.client.get(reverse("transaction_list"))
        self.assertEqual(response.status_code, 200)

    def test_team_create_page(self):
        response = self.client.get(reverse("team_create"))
        self.assertEqual(response.status_code, 200)