"""
Simple test script to verify the screening endpoints work correctly.
This is a manual verification script, not part of the automated test suite.
"""

import requests
import time
import os
from pathlib import Path

BASE_URL = "http://localhost:5000/api"


def test_screening_flow():
    """Test the complete screening flow."""
    print("Testing Resume Screening API Endpoints")
    print("=" * 60)

    # Step 1: Upload files
    print("\n1. Testing file upload...")

    job_desc_path = "data/sample_job_description.txt"
    resume_dir = "data/sample_resumes"

    if not os.path.exists(job_desc_path):
        print(f"❌ Job description file not found: {job_desc_path}")
        return

    if not os.path.exists(resume_dir):
        print(f"❌ Resume directory not found: {resume_dir}")
        return

    # Get resume files
    resume_files = list(Path(resume_dir).glob("*.txt"))
    if len(resume_files) < 3:
        print(f"❌ Need at least 3 resume files, found {len(resume_files)}")
        return

    # Prepare upload
    files = {
        'jobDescription': open(job_desc_path, 'rb')
    }

    # Add resume files
    resume_file_handles = []
    for resume_path in resume_files[:5]:  # Use first 5 resumes
        handle = open(resume_path, 'rb')
        resume_file_handles.append(handle)

    files['resumes'] = [(handle.name, handle)
                        for handle in resume_file_handles]

    try:
        response = requests.post(f"{BASE_URL}/upload", files={
            'jobDescription': open(job_desc_path, 'rb'),
            'resumes': [open(str(f), 'rb') for f in resume_files[:5]]
        })

        if response.status_code != 200:
            print(f"❌ Upload failed: {response.status_code}")
            print(f"   Response: {response.json()}")
            return

        upload_data = response.json()
        session_id = upload_data['sessionId']
        print(f"✓ Upload successful")
        print(f"  Session ID: {session_id}")
        print(f"  Resumes uploaded: {upload_data['resumeCount']}")

        # Step 2: Start screening
        print("\n2. Testing screening start...")

        response = requests.post(f"{BASE_URL}/screen", json={
            'sessionId': session_id
        })

        if response.status_code != 200:
            print(f"❌ Screening start failed: {response.status_code}")
            print(f"   Response: {response.json()}")
            return

        screen_data = response.json()
        print(f"✓ Screening started")
        print(f"  Status: {screen_data['status']}")

        # Step 3: Poll status
        print("\n3. Testing status polling...")

        max_polls = 60  # Maximum 60 seconds
        poll_count = 0

        while poll_count < max_polls:
            response = requests.get(f"{BASE_URL}/status/{session_id}")

            if response.status_code != 200:
                print(f"❌ Status check failed: {response.status_code}")
                return

            status_data = response.json()
            status = status_data['status']
            progress = status_data['progress']
            current_step = status_data['currentStep']

            print(f"  [{progress}%] {current_step}")

            if status == 'completed':
                print(f"✓ Screening completed!")
                break
            elif status == 'error':
                print(f"❌ Screening failed: {status_data['error']}")
                return

            time.sleep(1)
            poll_count += 1

        if poll_count >= max_polls:
            print(f"❌ Timeout waiting for screening to complete")
            return

        print("\n" + "=" * 60)
        print("✅ All endpoint tests passed!")

    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API server.")
        print("   Make sure the server is running: python run_api.py")
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
    finally:
        # Close file handles
        for handle in resume_file_handles:
            handle.close()


if __name__ == '__main__':
    test_screening_flow()
