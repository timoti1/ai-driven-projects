class PageUtil:
    """One-based pagination and keyword search."""

    def __init__(self, data, page_size):
        self.data = data
        self.page_size = page_size
        self.total_items = len(data)
        self.total_pages = (self.total_items + page_size - 1) // page_size

    def get_page(self, page_number):
        if page_number < 1 or page_number > self.total_pages:
            return []
        start = (page_number - 1) * self.page_size
        return self.data[start:start + self.page_size]

    def get_page_info(self, page_number):
        return {
            "current_page": page_number,
            "per_page": self.page_size,
            "total_pages": self.total_pages,
            "total_items": self.total_items,
            "has_previous": page_number > 1,
            "has_next": page_number < self.total_pages,
            "data": self.get_page(page_number),
        }

    def search(self, keyword):
        results = [item for item in self.data if str(keyword) in str(item)]
        return {
            "keyword": keyword,
            "total_results": len(results),
            "total_pages": (len(results) + self.page_size - 1) // self.page_size,
            "results": results,
        }
