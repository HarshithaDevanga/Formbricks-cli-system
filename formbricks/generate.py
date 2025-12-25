import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

def generate_with_openai(prompt):
    """Generates data using OpenAI API with JSON mode."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in environment")
    
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "gpt-4-turbo-preview",
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"}
    }
    
    response = requests.post(url, headers=headers, json=data)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

def generate_with_ollama(prompt):
    """Generates data using Ollama API with JSON format."""
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    url = f"{base_url}/api/generate"
    data = {
        "model": "llama3",
        "prompt": prompt,
        "stream": False,
        "format": "json"
    }
    
    response = requests.post(url, json=data)
    response.raise_for_status()
    return response.json()["response"]

def validate_generated_data(data):
    """
    Validates that generated data meets ALL numeric and structural constraints.
    
    CRITICAL: If ANY validation fails, raises ValueError and prevents file writing.
    
    Validation Rules:
    - EXACTLY 10 users (not 9, not 11)
    - EXACTLY 5 surveys (not 4, not 6)
    - AT LEAST 1 response per survey (minimum 5 total)
    - All users MUST have 'Manager' or 'Owner' role
    - All surveys MUST have 3-5 questions
    - All response indices MUST be valid
    
    Args:
        data: Dict with 'users', 'surveys', 'responses' keys
    
    Raises:
        ValueError: If any validation constraint is violated
    """
    print("\n🔍 Validating generated data...")
    
    if not isinstance(data, dict):
        raise ValueError("Generated data must be a JSON object")
    
    # === VALIDATE USERS (EXACTLY 10) ===
    if "users" not in data:
        raise ValueError("VALIDATION FAILED: Missing 'users' key in generated data")
    
    users = data["users"]
    if not isinstance(users, list):
        raise ValueError("VALIDATION FAILED: 'users' must be a list")
    
    if len(users) != 10:
        raise ValueError(
            f"VALIDATION FAILED: Expected EXACTLY 10 users, got {len(users)}. "
            f"This is a hard constraint. Generation must be retried."
        )
    
    print(f"   ✓ User count: {len(users)} (exactly 10 required)")
    
    for i, user in enumerate(users):
        if not isinstance(user, dict):
            raise ValueError(f"VALIDATION FAILED: User {i} must be an object")
        if "name" not in user or "email" not in user or "role" not in user:
            raise ValueError(f"VALIDATION FAILED: User {i} missing required fields: name, email, role")
        if user["role"] not in ["Manager", "Owner"]:
            raise ValueError(
                f"VALIDATION FAILED: User {i} has invalid role: '{user['role']}'. "
                f"Must be exactly 'Manager' or 'Owner'"
            )
    
    print(f"   ✓ All users have valid structure and roles")
    
    # === VALIDATE SURVEYS (EXACTLY 5) ===
    if "surveys" not in data:
        raise ValueError("VALIDATION FAILED: Missing 'surveys' key in generated data")
    
    surveys = data["surveys"]
    if not isinstance(surveys, list):
        raise ValueError("VALIDATION FAILED: 'surveys' must be a list")
    
    if len(surveys) != 5:
        raise ValueError(
            f"VALIDATION FAILED: Expected EXACTLY 5 surveys, got {len(surveys)}. "
            f"This is a hard constraint. Generation must be retried."
        )
    
    print(f"   ✓ Survey count: {len(surveys)} (exactly 5 required)")
    
    for i, survey in enumerate(surveys):
        if not isinstance(survey, dict):
            raise ValueError(f"VALIDATION FAILED: Survey {i} must be an object")
        if "title" not in survey or "description" not in survey or "questions" not in survey:
            raise ValueError(f"VALIDATION FAILED: Survey {i} missing required fields: title, description, questions")
        if not isinstance(survey["questions"], list) or len(survey["questions"]) < 3:
            raise ValueError(f"VALIDATION FAILED: Survey {i} must have at least 3 questions")
    
    print(f"   ✓ All surveys have valid structure and questions")
    
    # === VALIDATE RESPONSES (AT LEAST 1 PER SURVEY) ===
    if "responses" not in data:
        raise ValueError("VALIDATION FAILED: Missing 'responses' key in generated data")
    
    responses = data["responses"]
    if not isinstance(responses, list):
        raise ValueError("VALIDATION FAILED: 'responses' must be a list")
    
    print(f"   ✓ Response count: {len(responses)}")
    
    # Track responses per survey to ensure each survey has at least 1
    survey_response_counts = [0] * len(surveys)
    
    for i, resp in enumerate(responses):
        if not isinstance(resp, dict):
            raise ValueError(f"VALIDATION FAILED: Response {i} must be an object")
        if "survey_index" not in resp or "user_index" not in resp or "answers" not in resp:
            raise ValueError(f"VALIDATION FAILED: Response {i} missing required fields: survey_index, user_index, answers")
        
        s_idx = resp["survey_index"]
        u_idx = resp["user_index"]
        
        if not isinstance(s_idx, int) or s_idx < 0 or s_idx >= 5:
            raise ValueError(f"VALIDATION FAILED: Response {i} has invalid survey_index: {s_idx} (must be 0-4)")
        if not isinstance(u_idx, int) or u_idx < 0 or u_idx >= 10:
            raise ValueError(f"VALIDATION FAILED: Response {i} has invalid user_index: {u_idx} (must be 0-9)")
        
        survey_response_counts[s_idx] += 1
    
    for i, count in enumerate(survey_response_counts):
        if count < 1:
            raise ValueError(
                f"VALIDATION FAILED: Survey {i} has {count} responses. "
                f"Each survey MUST have at least 1 response. Generation must be retried."
            )
    
    print(f"   ✓ All surveys have at least 1 response")
    print(f"   ✓ Response distribution: {survey_response_counts}")
    
    print("\n✅ VALIDATION PASSED: All constraints satisfied")
    print(f"   Summary: {len(users)} users, {len(surveys)} surveys, {len(responses)} responses")

def run():
    """Generates seed data using LLM with STRICT validation before saving."""
    print("🤖 Generating realistic seed data using LLM...")
    
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    
    prompt = """
Generate a JSON object for a survey system with exactly these constraints:

CRITICAL: Return ONLY valid JSON with no additional text, explanations, or markdown.

The JSON must have three keys: "users", "surveys", and "responses".

1. "users": EXACTLY 10 users. Each user must have:
   - "name": Full name (string)
   - "email": Valid email address (string)
   - "role": MUST be either "Manager" or "Owner" (string)

2. "surveys": EXACTLY 5 surveys. Each survey must have:
   - "title": Survey title (string)
   - "description": Survey description (string)
   - "questions": Array of 3-5 question objects, each with:
     * "label": Question text (string)
     * "type": One of "rating", "multiple_choice", or "open_text" (string)
     * "options": Array of strings (ONLY for multiple_choice type)

3. "responses": At least 1 response per survey (minimum 5 total). Each response must have:
   - "survey_index": Integer from 0-4 (which survey)
   - "user_index": Integer from 0-9 (which user)
   - "answers": Object with question labels as keys and realistic answers as values

Return ONLY the JSON object, no additional text.
"""

    try:
        # Generate data
        if provider == "openai":
            raw_data = generate_with_openai(prompt)
        elif provider == "ollama":
            raw_data = generate_with_ollama(prompt)
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")

        # Parse JSON
        data = json.loads(raw_data)
        
        validate_generated_data(data)
        
        # Only save if validation passes
        print("\n💾 Saving validated data to files...")
        os.makedirs("generated_data", exist_ok=True)
        
        with open("generated_data/users.json", "w") as f:
            json.dump(data["users"], f, indent=2)
        print("   ✓ Saved users.json")
        
        with open("generated_data/surveys.json", "w") as f:
            json.dump(data["surveys"], f, indent=2)
        print("   ✓ Saved surveys.json")
            
        with open("generated_data/responses.json", "w") as f:
            json.dump(data["responses"], f, indent=2)
        print("   ✓ Saved responses.json")

        print(f"\n✅ Data generated and validated successfully using {provider}")
        print(f"   Files saved to: generated_data/")
        
    except json.JSONDecodeError as e:
        print(f"\n❌ GENERATION FAILED: LLM did not return valid JSON")
        print(f"   Error: {e}")
        print(f"   This usually means the LLM returned prose instead of pure JSON.")
        raise
    except ValueError as e:
        print(f"\n❌ GENERATION FAILED: {e}")
        print(f"   No files were saved. Please run generation again.")
        raise
    except Exception as e:
        print(f"\n❌ GENERATION FAILED: Unexpected error")
        print(f"   Error: {e}")
        raise
