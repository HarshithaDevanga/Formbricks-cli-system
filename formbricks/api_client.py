import os
import requests
from dotenv import load_dotenv

load_dotenv()

class FormbricksClient:
    """
    Client for interacting with Formbricks APIs.
    
    CRITICAL: This client maintains STRICT SEPARATION between two APIs:
    
    1. Management API (Authenticated)
       - For admin operations: users, surveys, roles
       - Requires API key authentication
       
    2. Client API (Public/Unauthenticated)
       - For public operations: response submission
       - No authentication required
    """
    
    def __init__(self):
        self.base_url = os.getenv("FORMBRICKS_URL", "http://localhost:3000").rstrip("/")
        self.mgmt_api_key = os.getenv("FORMBRICKS_MANAGEMENT_API_KEY")
        
        if not self.mgmt_api_key:
            raise ValueError("FORMBRICKS_MANAGEMENT_API_KEY is required")
        
        # <CHANGE> Explicitly separate API base URLs for clarity
        self.mgmt_api_base = f"{self.base_url}/api/v1/management"
        self.client_api_base = f"{self.base_url}/api/v1/client"
    
    # === MANAGEMENT API METHODS (Authenticated) ===
    
    def _get_mgmt_headers(self):
        """Returns headers for authenticated Management API calls ONLY."""
        return {
            "Content-Type": "application/json",
            "x-api-key": self.mgmt_api_key
        }
    
    def create_user(self, user_data):
        """
        Creates a user via MANAGEMENT API.
        
        API Used: Management API (authenticated)
        Endpoint: POST /api/v1/management/users
        
        Args:
            user_data: Dict with 'name', 'email', etc.
        
        Returns:
            Dict with created user data including 'id'
        
        Raises:
            Exception if creation fails
        """
        url = f"{self.mgmt_api_base}/users"
        response = requests.post(url, json=user_data, headers=self._get_mgmt_headers())
        
        if response.status_code not in [200, 201]:
            raise Exception(f"Failed to create user via Management API: {response.status_code} - {response.text}")
        
        result = response.json()
        return result.get("data", result)
    
    def assign_user_role(self, user_id, role):
        """
        Assigns a role (Manager or Owner) to a user via MANAGEMENT API.
        
        API Used: Management API (authenticated)
        Endpoint: PATCH /api/v1/management/users/{user_id}/role
        
        Args:
            user_id: The user's ID
            role: Either 'Manager' or 'Owner' (case-sensitive)
        
        Returns:
            Dict with updated user data
        
        Raises:
            ValueError if role is invalid
            Exception if API call fails
        """
        # <CHANGE> Strict validation - no implicit defaults allowed
        if role not in ["Manager", "Owner"]:
            raise ValueError(f"Invalid role: '{role}'. Must be exactly 'Manager' or 'Owner'")
        
        url = f"{self.mgmt_api_base}/users/{user_id}/role"
        payload = {"role": role}
        response = requests.patch(url, json=payload, headers=self._get_mgmt_headers())
        
        if response.status_code not in [200, 201]:
            raise Exception(
                f"CRITICAL: Failed to assign role '{role}' to user {user_id} via Management API. "
                f"Status: {response.status_code}, Response: {response.text}"
            )
        
        result = response.json()
        return result.get("data", result)

    def create_survey(self, survey_data):
        """
        Creates a survey via MANAGEMENT API.
        
        API Used: Management API (authenticated)
        Endpoint: POST /api/v1/management/surveys
        
        Args:
            survey_data: Dict with 'title', 'description', 'questions', etc.
        
        Returns:
            Dict with created survey data including 'id'
        
        Raises:
            Exception if creation fails
        """
        url = f"{self.mgmt_api_base}/surveys"
        response = requests.post(url, json=survey_data, headers=self._get_mgmt_headers())
        
        if response.status_code not in [200, 201]:
            raise Exception(f"Failed to create survey via Management API: {response.status_code} - {response.text}")
        
        result = response.json()
        return result.get("data", result)
    
    # === CLIENT API METHODS (Public/Unauthenticated) ===
    
    def _get_client_headers(self):
        """Returns headers for unauthenticated Client API calls ONLY."""
        return {
            "Content-Type": "application/json"
        }
    
    def submit_response(self, survey_id, response_data):
        """
        Submits a survey response via CLIENT API (public, unauthenticated).
        
        API Used: Client API (public)
        Endpoint: POST /api/v1/client/responses
        
        Args:
            survey_id: The survey's ID
            response_data: Dict with 'userId', 'finished', 'values', etc.
        
        Returns:
            Dict with submitted response data
        
        Raises:
            Exception if submission fails
        """
        url = f"{self.client_api_base}/responses"
        payload = {
            "surveyId": survey_id,
            **response_data
        }
        # <CHANGE> Explicitly use Client API headers (no authentication)
        response = requests.post(url, json=payload, headers=self._get_client_headers())
        
        if response.status_code not in [200, 201]:
            raise Exception(f"Failed to submit response via Client API: {response.status_code} - {response.text}")
        
        result = response.json()
        return result.get("data", result)
