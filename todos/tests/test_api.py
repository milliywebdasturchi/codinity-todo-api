from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from todos.models import Todo


class TodoCrudTests(APITestCase):
    def setUp(self):
        self.todo = Todo.objects.create(title="Buy milk", description="2 litres")
        self.list_url = reverse("todo-list")
        self.detail_url = reverse("todo-detail", args=[self.todo.pk])

    def test_list_todos(self):
        Todo.objects.create(title="Write tests", completed=True)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["results"]), 2)

    def test_filter_by_completed(self):
        Todo.objects.create(title="Done task", completed=True)

        done = self.client.get(self.list_url, {"completed": "true"})
        open_ = self.client.get(self.list_url, {"completed": "false"})

        self.assertEqual([t["title"] for t in done.data["results"]], ["Done task"])
        self.assertEqual([t["title"] for t in open_.data["results"]], ["Buy milk"])

    def test_create_todo(self):
        payload = {"title": "Learn Django", "description": "DRF basics"}

        response = self.client.post(self.list_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 2)
        self.assertEqual(response.data["title"], "Learn Django")
        self.assertFalse(response.data["completed"])
        for field in ("id", "created_at", "updated_at"):
            self.assertIn(field, response.data)

    def test_create_with_title_only_uses_defaults(self):
        response = self.client.post(self.list_url, {"title": "Minimal"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["description"], "")
        self.assertFalse(response.data["completed"])

    def test_retrieve_todo(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.todo.pk)
        self.assertEqual(response.data["title"], "Buy milk")

    def test_retrieve_missing_todo_returns_404(self):
        response = self.client.get(reverse("todo-detail", args=[9999]))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_full_update_todo(self):
        payload = {"title": "Buy bread", "description": "", "completed": True}

        response = self.client.put(self.detail_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, "Buy bread")
        self.assertTrue(self.todo.completed)

    def test_partial_update_todo(self):
        response = self.client.patch(self.detail_url, {"completed": True}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo.refresh_from_db()
        self.assertTrue(self.todo.completed)
        self.assertEqual(self.todo.title, "Buy milk")

    def test_delete_todo(self):
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Todo.objects.filter(pk=self.todo.pk).exists())

    def test_read_only_fields_are_ignored(self):
        original_created = self.todo.created_at

        self.client.patch(
            self.detail_url,
            {"id": 555, "created_at": "2000-01-01T00:00:00Z"},
            format="json",
        )

        self.todo.refresh_from_db()
        self.assertEqual(Todo.objects.count(), 1)
        self.assertFalse(Todo.objects.filter(pk=555).exists())
        self.assertEqual(self.todo.created_at, original_created)


class TodoValidationTests(APITestCase):
    def setUp(self):
        self.list_url = reverse("todo-list")

    def assert_title_error(self, payload):
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("title", response.data)
        self.assertEqual(Todo.objects.count(), 0)

    def test_title_is_required(self):
        self.assert_title_error({"description": "No title"})

    def test_empty_title_is_rejected(self):
        self.assert_title_error({"title": ""})

    def test_whitespace_title_is_rejected(self):
        self.assert_title_error({"title": "   "})

    def test_too_long_title_is_rejected(self):
        self.assert_title_error({"title": "x" * (Todo.TITLE_MAX_LENGTH + 1)})

    def test_max_length_title_is_accepted(self):
        title = "x" * Todo.TITLE_MAX_LENGTH
        response = self.client.post(self.list_url, {"title": title}, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_title_is_trimmed(self):
        response = self.client.post(self.list_url, {"title": "  Read a book  "}, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], "Read a book")

    def test_invalid_completed_value_is_rejected(self):
        response = self.client.post(
            self.list_url, {"title": "Task", "completed": "maybe"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("completed", response.data)

    def test_update_with_blank_title_is_rejected(self):
        todo = Todo.objects.create(title="Keep me")

        response = self.client.patch(
            reverse("todo-detail", args=[todo.pk]), {"title": ""}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        todo.refresh_from_db()
        self.assertEqual(todo.title, "Keep me")
