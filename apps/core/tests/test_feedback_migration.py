from django.apps import apps
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class TestFeedbackTokenMigration(TransactionTestCase):
    # Keep Wagtail's initial pages and collections available to the test suite.
    available_apps = ["apps.core"]

    def test_existing_feedback_is_preserved_and_gets_unique_tokens(self):
        # The migration executor needs the full graph, including Wagtail.
        apps.unset_available_apps()
        self.addCleanup(apps.set_available_apps, self.available_apps)

        before = [("core", "0013_remove_contentpage_table_of_contents")]
        after = [("core", "0014_feedback_token")]

        def migrate(targets):
            return MigrationExecutor(connection).migrate(targets).apps

        latest = MigrationExecutor(connection).loader.graph.leaf_nodes()
        self.addCleanup(migrate, latest)
        old_apps = migrate(before)
        OldFeedback = old_apps.get_model("core", "Feedback")
        page_id = old_apps.get_model("wagtailcore", "Page").objects.get(depth=1).pk
        expected = {}
        for vote, comment in (("happy", "Thanks"), ("unhappy", "Needs examples")):
            item = OldFeedback.objects.create(
                page_id=page_id, feedback=vote, feedback_text=comment
            )
            expected[item.pk] = (page_id, vote, comment)

        new_apps = migrate(after)
        Feedback = new_apps.get_model("core", "Feedback")
        items = list(Feedback.objects.all())
        self.assertEqual(
            {
                item.pk: (item.page_id, item.feedback, item.feedback_text)
                for item in items
            },
            expected,
        )
        self.assertEqual([item.token.version for item in items], [4, 4])
        self.assertEqual(len({item.token for item in items}), 2)
        self.assertIsNotNone(Feedback.objects.create(page_id=page_id).token)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Feedback.objects.create(page_id=page_id, token=items[0].token)
