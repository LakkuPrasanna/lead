// Minimal API config for Pipeline Leads functionality
// Prefers the backend URL from .env so local servers can be used during dev.
import { REACT_APP_API_BASE_URL } from '@env';

const API_BASE_URL = REACT_APP_API_BASE_URL || 'https://mithra.dhruvatara.com/api/';

// Debug: Log the API base URL being used
console.log('API Base URL:', API_BASE_URL);
console.log('REACT_APP_API_BASE_URL from .env:', REACT_APP_API_BASE_URL);

// Dropdown / utility data
export const API_SALES_SERVICE_DROPDOWN_GET = `${API_BASE_URL}DropDownData/`;
export const API_EMP_INFO_DROPDOWN_GET = `${API_BASE_URL}get_employees_by_division/?Division=`;
export const API_EMP_INFO_DROPDOWN_WITHOUT_DIVISION_GET = `${API_BASE_URL}get_employees_by_division/`;

// Pipeline list and details
export const API_PIPELINE_GET = `${API_BASE_URL}lead_view/`;
export const API_PIPELINE_PATCH = `${API_BASE_URL}Lead_Opp_View/?Lead_OPP_Id=`;
export const API_GET_DISCUSSION_END_DATA = `${API_BASE_URL}get_discussion_end_data/`;

// Leads / opportunities creation & assignment
//export const API_ADD_LEADS_POST = `${API_BASE_URL}Lead_Opp_View/`;
export const API_ADD_LEADS_POST = `${API_BASE_URL}lead_view/`;
export const API_ADD_ASSIGN_POST = `${API_BASE_URL}Assign_Opprtunity_View/`;
export const API_GET_LEAD_DATA = `${API_BASE_URL}Get_Lead_Data/`;
export const API_SEARCH_ALL_IN_LEADS_ASSIGN = `${API_BASE_URL}search_all/`;
export const API_UPDATE_LEAD_OPPORTUNITY = `${API_BASE_URL}Update_Lead_Opprtunity/`;

// Discussion & location tracking around visits
export const API_SALES_POST = `${API_BASE_URL}Salesview/`;
export const API_DISCUSSION_END_POST = `${API_BASE_URL}Discussion_End_Post/`;
export const API_NEXT_VISIT_DATE = `${API_BASE_URL}Next_Visit_Date/`;

// Bank and lead status
export const API_POST_BANK = `${API_BASE_URL}post_bank/`;
export const API_GET_BANKS = `${API_BASE_URL}lead_banks_view/`;

// Dashboard overview
export const API_DASHBOARD_OVERVIEW = `${API_BASE_URL}dashboard_overview/`;


