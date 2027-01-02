class HRManagementSystem:
    """
    This is a class as personnel management system that implements functions such as adding, deleting, querying, and updating employees
    """

    def __init__(self):
        """
        Initialize the HRManagementSystem with an attribute employees, which is an empty dictionary.
        """
        self.employees = {}

    def add_employee(self, employee_id, name, position, department, salary):
        """
        Add a new employee to the HRManagementSystem.
        """
        if employee_id in self.employees:
            return False
        self.employees[employee_id] = {
            'name': name,
            'position': position,
            'department': department,
            'salary': salary,
        }
        return True

    def remove_employee(self, employee_id):
        """
        Remove an employee from the HRManagementSystem.
        """
        if employee_id not in self.employees:
            return False
        del self.employees[employee_id]
        return True

    def update_employee(self, employee_id: int, employee_info: dict):
        """
        Update an employee's information in the HRManagementSystem.
        """
        if employee_id not in self.employees:
            return False
        self.employees[employee_id] = dict(employee_info)
        return True

    def get_employee(self, employee_id):
        """
        Get an employee's information. Returns False if not found.
        """
        if employee_id not in self.employees:
            return False
        return self.employees[employee_id]

    def list_employees(self):
        """
        List all employees' information, including their employee ID.
        """
        return {
            emp_id: dict(info, employee_ID=emp_id)
            for emp_id, info in self.employees.items()
        }