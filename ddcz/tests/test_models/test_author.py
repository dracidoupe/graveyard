from django.test import SimpleTestCase, TestCase

from ddcz.models import Author, Quest

from ..model_generator import get_valid_article_chain


class TestAuthorLinkRender(SimpleTestCase):
    def setUp(self):
        super().setUp()

        data = get_valid_article_chain()

        self.user = data["user"]
        self.author_user = data["author"]
        self.article = data["article"]

    def test_name_inferred(self):
        self.assertEqual("Author", self.author_user.name)

    def test_profile_url_inferred(self):
        self.assertEqual("/autor/1-author/", self.author_user.profile_url)


class TestAuthorSlug(SimpleTestCase):
    def test_unsluggable_name_falls_back(self):
        author = Author(
            id=2, author_type=Author.ANONYMOUS_USER_TYPE, anonymous_user_nick="???"
        )

        self.assertEqual("neznamy", author.slug)
        self.assertEqual("/autor/2-neznamy/", author.profile_url)

    def test_website_profile_url_uses_website_slug(self):
        author = Author(id=3, author_type=Author.WEBSITE_TYPE, website="Example.cz")

        self.assertEqual("/autor/3-example-cz/", author.profile_url)


class TestAuthorCretionsList(TestCase):
    fixtures = ["pages"]

    def setUp(self):
        super().setUp()

        data = get_valid_article_chain()

        self.user = data["user"]
        self.author_user = data["author"]
        self.article = data["article"]

        self.quest = Quest(
            name="Example Quest",
            author=self.author_user,
            author_nick=self.user.nick,
            author_mail=self.user.email,
            is_published=Quest.CREATION_APPROVED,
        )

        self.user.save()
        self.author_user.save()
        self.article.save()
        self.quest.save()

    def test_author_relation_saved_properly(self):
        self.assertEqual(self.author_user, self.article.author)
        self.assertEqual(self.author_user, Quest.objects.all()[0].author)

    def test_author_creations_pages_returned(self):
        author_creations = self.author_user.get_all_creations()

        self.assertEqual(["clanky", "dobrodruzstvi"], list(author_creations))

    def test_author_creations_returned(self):
        author_creations = self.author_user.get_all_creations()

        self.assertEqual(
            "Example Quest", author_creations["dobrodruzstvi"]["creations"][0].name
        )
        self.assertEqual(
            "Test Article", author_creations["clanky"]["creations"][0].name
        )

    def test_author_pages_returned(self):
        author_creations = self.author_user.get_all_creations()

        self.assertEqual("clanky", author_creations["clanky"]["page"].slug)


class TestAnoymousAuthorTranslates(TestCase):
    def setUp(self):
        # Pathological date found in the wild
        self.author = Author.objects.create(
            author_type=Author.ANONYMOUS_USER_TYPE,
        )

    def test_anonymous_type_recognized_from_data(self):
        self.assertEqual("a", Author.objects.all()[0].author_type)


class TestAuthorMigrationError(TestCase):
    def test_name_logs_warning_for_missing_display_name(self):
        author = Author.objects.create(
            author_type=Author.WEBSITE_TYPE,
            website="",
        )
        # This should trigger the logger.warning
        with self.assertLogs("ddcz.models.used.creations", level="WARNING") as cm:
            name = author.name
            self.assertEqual("Neznámý", name)
            self.assertTrue(
                any("MIGRATION_ERROR no display_name" in output for output in cm.output)
            )

    def test_name_logs_warning_for_anonymous_missing_display_name(self):
        author = Author.objects.create(
            author_type=Author.ANONYMOUS_USER_TYPE,
            anonymous_user_nick="",
        )
        with self.assertLogs("ddcz.models.used.creations", level="WARNING") as cm:
            name = author.name
            self.assertEqual("Neznámý", name)
            self.assertTrue(
                any("MIGRATION_ERROR no display_name" in output for output in cm.output)
            )
