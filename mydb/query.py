class QueryMixin:
    def query(
        self,
        sort_by=None,
        reverse=False,
        limit=None,
        logic="AND",  # NEW: support AND / OR between criteria
        **criteria
    ) -> dict:
        """
        Query database records with support for:
          - Exact match (field=value)
          - Partial match: __contains, __startswith, __endswith
          - Range queries: __gte, __lte, __between
          - Multiple conditions with AND/OR
          - Sorting & limiting results

        Example:
            db.query(age__gte=25, city__contains="Y", sort_by="age", reverse=True, limit=5)
            db.query(age__between=(20, 30), name__contains="A", logic="OR", sort_by="name")
        """
        if not criteria:
            results = dict(self.data)
        else:
            results = {}
            for key, record in self.data.items():
                match_results = [
                    self._match_condition(record, field_expr, value)
                    for field_expr, value in criteria.items()
                ]

                if logic.upper() == "AND":
                    if all(match_results):
                        results[key] = record
                elif logic.upper() == "OR":
                    if any(match_results):
                        results[key] = record
                else:
                    raise ValueError("logic must be 'AND' or 'OR'")

        # Sorting
        if sort_by:
            try:
                results = dict(
                    sorted(
                        results.items(),
                        key=lambda item: item[1].get(sort_by),
                        reverse=reverse
                    )
                )
            except Exception as e:
                print(f"⚠ Sorting failed: {e}")

        # Limit
        if limit is not None and isinstance(limit, int):
            results = dict(list(results.items())[:limit])

        return results

    def _match_condition(self, record, field_expr, value) -> bool:
        """Check if a single field condition matches."""
        if "__" in field_expr:
            field, op = field_expr.split("__", 1)
        else:
            field, op = field_expr, "eq"

        field_value = record.get(field)

        # Exact match
        if op == "eq":
            return field_value == value

        # Partial matches
        if op == "contains":
            return isinstance(field_value, str) and str(value) in field_value
        if op == "startswith":
            return isinstance(field_value, str) and field_value.startswith(str(value))
        if op == "endswith":
            return isinstance(field_value, str) and field_value.endswith(str(value))

        # Ranges
        if op == "gte":
            return field_value is not None and field_value >= value
        if op == "lte":
            return field_value is not None and field_value <= value
        if op == "between":
            if not (isinstance(value, (list, tuple)) and len(value) == 2):
                raise ValueError("between expects a tuple/list of two values")
            start, end = value
            return field_value is not None and start <= field_value <= end

        # LIKE (case-insensitive contains)
        if op == "like":
            return isinstance(field_value, str) and str(value).lower() in field_value.lower()

        return False
