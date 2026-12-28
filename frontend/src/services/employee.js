import API from "./api";

const EmployeeService = {
  // ============================================
  // CURRENT USER / PROFILE
  // ============================================

  /**
   * GET /api/employees/me/ - Get current logged-in employee profile
   */
  getMyProfile: async () => {
    try {
      console.log("👤 Fetching current employee profile...");
      const response = await API.get("api/employees/me/");
      console.log("✅ getMyProfile response:", response.data);
      return response;
    } catch (err) {
      console.error("❌ getMyProfile error:", err);
      throw err;
    }
  },

  // ============================================
  // CRUD OPERATIONS
  // ============================================

  /**
   * GET /api/employees/ - List all employees (with pagination support)
   */
  listEmployees: async (params = {}) => {
    try {
      console.log("🔄 Fetching employees with params:", params);
      const response = await API.get("api/employees/", { params });
      console.log("✅ listEmployees response:", response);
      console.log("   Data structure:", {
        has_data: !!response.data,
        has_results: !!response.data?.results,
        is_array: Array.isArray(response.data),
        type: typeof response.data,
      });
      return response;
    } catch (err) {
      console.error("❌ listEmployees error:", err);
      console.error("Error details:", {
        message: err.message,
        status: err.response?.status,
        data: err.response?.data,
      });
      throw err;
    }
  },

  /**
   * POST /api/employees/ - Create new employee
   */
  createEmployee: async (employeeData) => {
    try {
      console.log("📝 Creating employee...");
      const response = await API.post("api/employees/", employeeData);
      console.log("✅ createEmployee response:", response.data);
      return response;
    } catch (err) {
      console.error("❌ createEmployee error:", err);
      throw err;
    }
  },

  /**
   * GET /api/employees/{id}/ - Get specific employee
   */
  getProfile: async (id) => {
    try {
      console.log(`👤 Fetching employee ${id}...`);
      const response = await API.get(`api/employees/${id}/`);
      console.log("✅ getProfile response:", response.data);
      return response;
    } catch (err) {
      console.error("❌ getProfile error:", err);
      throw err;
    }
  },

  /**
   * PUT /api/employees/{id}/ - Full update employee
   */
  updateEmployee: async (id, employeeData) => {
    try {
      console.log(`✏️ Updating employee ${id}...`);
      const response = await API.put(`api/employees/${id}/`, employeeData);
      console.log("✅ updateEmployee response:", response.data);
      return response;
    } catch (err) {
      console.error("❌ updateEmployee error:", err);
      throw err;
    }
  },

  /**
   * PATCH /api/employees/{id}/ - Partial update employee
   */
  partialUpdateEmployee: async (id, employeeData) => {
    try {
      console.log(`✏️ Partially updating employee ${id}...`);
      const response = await API.patch(`api/employees/${id}/`, employeeData);
      console.log("✅ partialUpdateEmployee response:", response.data);
      return response;
    } catch (err) {
      console.error("❌ partialUpdateEmployee error:", err);
      throw err;
    }
  },

  /**
   * DELETE /api/employees/{id}/ - Delete employee
   */
  deleteEmployee: async (id) => {
    try {
      console.log(`🗑️ Deleting employee ${id}...`);
      const response = await API.delete(`api/employees/${id}/`);
      console.log("✅ deleteEmployee response:", response.data);
      return response;
    } catch (err) {
      console.error("❌ deleteEmployee error:", err);
      throw err;
    }
  },

  // ============================================
  // FILTERING & SEARCHING
  // ============================================

  /**
   * Search employees by name or email
   */
  search: async (query) => {
    try {
      console.log(`🔍 Searching employees for: ${query}`);
      const response = await API.get("api/employees/", {
        params: { search: query },
      });
      console.log("✅ search response:", response.data);
      return response;
    } catch (err) {
      console.error("❌ search error:", err);
      throw err;
    }
  },

  /**
   * Get employees by department
   */
  getByDepartment: async (departmentId) => {
    try {
      console.log(`🏢 Fetching employees by department: ${departmentId}`);
      const response = await API.get("api/employees/", {
        params: { department: departmentId },
      });
      console.log("✅ getByDepartment response:", response.data);
      return response;
    } catch (err) {
      console.error("❌ getByDepartment error:", err);
      throw err;
    }
  },

  /**
   * Get employees by user type (supervisor or employee_agent)
   */
  getByUserType: async (userType) => {
    try {
      console.log(`👥 Fetching employees by type: ${userType}`);
      const response = await API.get("api/employees/", {
        params: { user_type: userType },
      });
      console.log("✅ getByUserType response:", response.data);
      return response;
    } catch (err) {
      console.error("❌ getByUserType error:", err);
      throw err;
    }
  },

  /**
   * Get active employees only
   */
  getActiveEmployees: async () => {
    try {
      console.log("✅ Fetching active employees...");
      const response = await API.get("api/employees/", {
        params: { is_active: true },
      });
      console.log("✅ getActiveEmployees response:", response.data);
      return response;
    } catch (err) {
      console.error("❌ getActiveEmployees error:", err);
      throw err;
    }
  },

  /**
   * Get inactive employees
   */
  getInactiveEmployees: async () => {
    try {
      console.log("❌ Fetching inactive employees...");
      const response = await API.get("api/employees/", {
        params: { is_active: false },
      });
      console.log("✅ getInactiveEmployees response:", response.data);
      return response;
    } catch (err) {
      console.error("❌ getInactiveEmployees error:", err);
      throw err;
    }
  },

  // ============================================
  // UTILITY METHODS
  // ============================================

  /**
   * Build full name from employee object
   */
  getFullName: (employee) => {
    if (!employee || !employee.user) return "Unknown";
    const firstName = employee.user?.first_name || "";
    const lastName = employee.user?.last_name || "";
    return `${firstName} ${lastName}`.trim() || "Unknown";
  },

  /**
   * Get employee display name with department
   */
  getDisplayName: (employee) => {
    const fullName = EmployeeService.getFullName(employee);
    const dept = employee.department?.name ? ` (${employee.department.name})` : "";
    return `${fullName}${dept}`;
  },

  /**
   * Check if employee is supervisor
   */
  isSupervisor: (employee) => {
    return employee?.user_type === "supervisor";
  },

  /**
   * Check if employee is active
   */
  isActive: (employee) => {
    return employee?.is_active === true;
  },

  /**
   * Get employee status badge text
   */
  getStatusBadge: (employee) => {
    if (!employee?.is_active) return "Inactive";
    if (employee?.user_type === "supervisor") return "Supervisor";
    return "Employee";
  },

  /**
   * Calculate employee tenure in years
   */
  getTenureYears: (employee) => {
    if (!employee?.hire_date) return 0;
    const hireDate = new Date(employee.hire_date);
    const today = new Date();
    return Math.floor((today - hireDate) / (365.25 * 24 * 60 * 60 * 1000));
  },

  /**
   * Format employee object for display
   */
  formatForDisplay: (employee) => {
    if (!employee) return null;
    return {
      id: employee.id,
      fullName: EmployeeService.getFullName(employee),
      email: employee.user?.email,
      department: employee.department?.name,
      userType: employee.user_type,
      hireDate: employee.hire_date,
      isActive: employee.is_active,
      isSupervisor: employee.user_type === "supervisor",
      status: EmployeeService.getStatusBadge(employee),
      tenure: EmployeeService.getTenureYears(employee),
    };
  },
};

export default EmployeeService;