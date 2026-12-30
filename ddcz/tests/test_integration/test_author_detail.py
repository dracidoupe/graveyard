from django.test import TestCase

from ddcz.models import Author

from ..model_generator import get_valid_article_chain


class TestAuthorDetail(TestCase):
    fixtures = ["pages"]

    def setUp(self):
        super().setUp()

        data = get_valid_article_chain()
        data["user"].save()
        data["author"].user = data["user"]
        data["author"].save()
        data["article"].author = data["author"]
        data["article"].save()

        self.author = data["author"]
        self.unsluggable_author = Author.objects.create(
            id=2, author_type=Author.ANONYMOUS_USER_TYPE, anonymous_user_nick="???"
        )

    def test_canonical_url_renders(self):
        response = self.client.get(f"/autor/{self.author.pk}-author/")
        self.assertEqual(200, response.status_code)

    def test_id_only_redirects_to_canonical(self):
        response = self.client.get(f"/autor/{self.author.pk}/")
        self.assertRedirects(
            response, f"/autor/{self.author.pk}-author/", status_code=301
        )

    def test_wrong_slug_redirects_to_canonical(self):
        response = self.client.get(f"/autor/{self.author.pk}-wrong/")
        self.assertRedirects(
            response, f"/autor/{self.author.pk}-author/", status_code=301
        )

    def test_unsluggable_author_renders_with_fallback_slug(self):
        response = self.client.get(f"/autor/{self.unsluggable_author.pk}-neznamy/")
        self.assertEqual(200, response.status_code)

    def test_unsluggable_author_id_only_redirects_to_fallback_slug(self):
        response = self.client.get(f"/autor/{self.unsluggable_author.pk}/")
        self.assertRedirects(
            response,
            f"/autor/{self.unsluggable_author.pk}-neznamy/",
            status_code=301,
        )

    def test_unknown_author_not_found(self):
        response = self.client.get("/autor/999999/")
        self.assertEqual(404, response.status_code)
