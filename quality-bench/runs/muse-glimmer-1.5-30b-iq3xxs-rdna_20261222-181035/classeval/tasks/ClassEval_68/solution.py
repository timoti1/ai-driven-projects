
class PageUtil:
    def __init__(self, data, page_size):
        self.data=data; self.page_size=page_size; self.total_items=len(data); self.total_pages=(len(data)+page_size-1)//page_size if page_size else 0
    def get_page(self, page_number):
        if page_number<1 or page_number>self.total_pages: return []
        return self.data[(page_number-1)*self.page_size:page_number*self.page_size]
    def get_page_info(self, page_number):
        return {"current_page":page_number,"per_page":self.page_size,"total_pages":self.total_pages,"total_items":self.total_items,"has_previous":page_number>1,"has_next":page_number<self.total_pages,"data":self.get_page(page_number)}
    def search(self, keyword):
        results=[d for d in self.data if keyword in str(d)]
        return {"keyword":keyword,"total_results":len(results),"total_pages":(len(results)+self.page_size-1)//self.page_size if self.page_size else 0,"results":results}
