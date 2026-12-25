from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """统一分页：支持 page / page_size，最大 500 条（导出场景）。"""

    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 500

    def get_page_size(self, request):
        size = request.query_params.get('pageSize') or request.query_params.get('page_size')
        if size:
            try:
                return min(int(size), self.max_page_size)
            except (TypeError, ValueError):
                return self.page_size
        return self.page_size
