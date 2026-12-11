from rest_framework import viewsets

from .models import Todo
from .serializers import TodoSerializer


class TodoViewSet(viewsets.ModelViewSet):
    """List, create, retrieve, update and delete todos.

    Optional filter: ``?completed=true`` or ``?completed=false``.
    """

    serializer_class = TodoSerializer

    def get_queryset(self):
        queryset = Todo.objects.all()
        completed = self.request.query_params.get("completed")
        if completed is not None:
            value = completed.lower()
            if value in {"true", "1"}:
                queryset = queryset.filter(completed=True)
            elif value in {"false", "0"}:
                queryset = queryset.filter(completed=False)
        return queryset
