class PageUtil:
    """
    PageUtil class is a versatile utility for handling pagination and search functionalities in an efficient and convenient manner.
    """

    def __init__(self, data, page_size):
        """
        Initialize the PageUtil object with the given data and page size.
        """
        self.data = data
        self.page_size = page_size
        self.total_items = len(data)
        self.total_pages = (self.total_items + page_size - 1) // page_size

    def get_page(self, page_number):
        """
        Retrieve a specific page of data.
        """
        if page_number < 1 or page_number > self.total_pages:
            return []
        start = (page_number - 1) * self.page_size
        return self.data[start:start + self.page_size]

    def get_page_info(self, page_number):
        """
        Retrieve information about a specific page.
        """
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
        """
        Search for items in the data that contain the given keyword.
        """
        results = [item for item in self.data if keyword in str(item)]
        total_pages = max(1, (len(results) + self.page_size - 1) // self.page_size)
        return {
            "keyword": keyword,
            "total_results": len(results),
            "total_pages": total_pages,
            "results": results,
        }