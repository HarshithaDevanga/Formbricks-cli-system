import json
import os
from .api_client import FormbricksClient

def load_json(filename):
    """Loads a JSON file from the generated_data directory."""
    path = os.path.join("generated_data", filename)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Required data file {filename} not found in generated_data/")
    with open(path, "r") as f:
        return json.load(f)

def run():
    """
    Seeds generated data into Formbricks with explicit API separation.
    
    Process:
    1. Create users via Management API
    2. Assign roles via Management API (MANDATORY)
    3. Create surveys via Management API
    4. Submit responses via Client API (public)
    """
    print("🌱 Seeding data into Formbricks via API...")
    client = FormbricksClient()

    try:
        # Load generated data
        users_data = load_json("users.json")
        surveys_data = load_json("surveys.json")
        responses_data = load_json("responses.json")

        print(f"📂 Loaded: {len(users_data)} users, {len(surveys_data)} surveys, {len(responses_data)} responses")

        # === STEP 1: Create Users via MANAGEMENT API ===
        print("\n" + "="*60)
        print("STEP 1: Creating users via MANAGEMENT API (authenticated)")
        print("="*60)
        user_ids = []
        
        for i, user in enumerate(users_data):
            print(f"\n👤 Creating user {i+1}/{len(users_data)}: {user['email']}")
            
            created_user = client.create_user({
                "name": user["name"],
                "email": user["email"]
            })
            
            user_id = created_user.get("id")
            if not user_id:
                raise Exception(f"CRITICAL: Failed to get user ID for {user['email']} from Management API")
            
            print(f"   ✓ User created with ID: {user_id}")
            user_ids.append(user_id)
            
            # === STEP 2: Assign Role via MANAGEMENT API (MANDATORY) ===
            role = user["role"]
            print(f"   🔐 Assigning role '{role}' to user {user_id} via MANAGEMENT API...")
            
            try:
                client.assign_user_role(user_id, role)
                print(f"   ✓ Role '{role}' successfully assigned to user {user_id}")
            except Exception as e:
                print(f"   ✗ CRITICAL FAILURE: Could not assign role '{role}' to user {user_id}")
                raise Exception(f"Role assignment failed for user {user_id}: {e}")

        print(f"\n✅ Successfully created {len(user_ids)} users with assigned roles via MANAGEMENT API")

        # === STEP 3: Create Surveys via MANAGEMENT API ===
        print("\n" + "="*60)
        print("STEP 3: Creating surveys via MANAGEMENT API (authenticated)")
        print("="*60)
        survey_ids = []
        
        for i, survey in enumerate(surveys_data):
            print(f"\n📝 Creating survey {i+1}/{len(surveys_data)}: {survey['title']}")
            
            created_survey = client.create_survey({
                "title": survey["title"],
                "description": survey["description"],
                "questions": survey["questions"]
            })
            
            survey_id = created_survey.get("id")
            if not survey_id:
                raise Exception(f"CRITICAL: Failed to get survey ID for '{survey['title']}' from Management API")
            
            print(f"   ✓ Survey created with ID: {survey_id}")
            survey_ids.append(survey_id)

        print(f"\n✅ Successfully created {len(survey_ids)} surveys via MANAGEMENT API")

        # === STEP 4: Submit Responses via CLIENT API ===
        print("\n" + "="*60)
        print("STEP 4: Submitting responses via CLIENT API (public, unauthenticated)")
        print("="*60)
        
        for i, resp in enumerate(responses_data):
            s_idx = resp["survey_index"]
            u_idx = resp["user_index"]
            
            # Validate indices
            if s_idx >= len(survey_ids):
                print(f"⚠️  Skipping response {i+1}: invalid survey_index {s_idx}")
                continue
            if u_idx >= len(user_ids):
                print(f"⚠️  Skipping response {i+1}: invalid user_index {u_idx}")
                continue
            
            survey_id = survey_ids[s_idx]
            user_id = user_ids[u_idx]
            
            print(f"\n🗳️  Response {i+1}/{len(responses_data)}")
            print(f"   Survey ID: {survey_id} (index {s_idx})")
            print(f"   User ID: {user_id} (index {u_idx})")
            
            try:
                client.submit_response(survey_id, {
                    "finished": True,
                    "values": resp["answers"],
                    "userId": user_id
                })
                print(f"   ✓ Response submitted successfully via CLIENT API")
            except Exception as e:
                print(f"   ✗ Failed to submit response: {e}")
                raise

        print(f"\n✅ Successfully submitted {len(responses_data)} responses via CLIENT API")
        
        print("\n" + "="*60)
        print("🎉 SEEDING COMPLETED SUCCESSFULLY!")
        print("="*60)
        print(f"Summary:")
        print(f"  - {len(user_ids)} users created and roles assigned (Management API)")
        print(f"  - {len(survey_ids)} surveys created (Management API)")
        print(f"  - {len(responses_data)} responses submitted (Client API)")

    except FileNotFoundError as e:
        print(f"\n❌ ERROR: Missing data file")
        print(f"   {e}")
        print(f"   Run 'python main.py formbricks generate' first")
        raise
    except Exception as e:
        print(f"\n❌ ERROR: Seeding failed")
        print(f"   {e}")
        print(f"\n   Note: Partial data may have been created in Formbricks.")
        print(f"   Consider running 'python main.py formbricks down' and 'python main.py formbricks up' to reset.")
        raise
