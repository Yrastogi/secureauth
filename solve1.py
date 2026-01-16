#!/usr/bin/env python3
"""
Automated Registration Script for Security Challenge
Bypasses anti-bot protection by replicating browser behavior
"""

import requests
import hashlib
import base64
import json
import time
import random
import string
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

BASE_URL = "http://51.195.24.179:8000"

# Cryptographic keys extracted from obfuscated code
KEY = b"CandidateTestKey"
IV = b"CandidateTest_IV"

def generate_random_string(length):
    """Generate random alphanumeric string"""
    chars = string.ascii_uppercase + string.ascii_lowercase + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def encrypt_payload(data):
    """Encrypt payload using AES-CBC (matching CryptoJS behavior)"""
    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    json_data = json.dumps(data, separators=(',', ':'))
    encrypted = cipher.encrypt(pad(json_data.encode(), AES.block_size))
    return base64.b64encode(encrypted).decode()

def solve_math(c1_b64, c2_b64, c3_b64):
    """Solve the math challenge: (c1 * c2 + c3) % 1000"""
    c1 = int(base64.b64decode(c1_b64))
    c2 = int(base64.b64decode(c2_b64))
    c3 = int(base64.b64decode(c3_b64))
    result = (c1 * c2 + c3) % 1000
    return result

def solve_sequence(seq_array):
    """Solve sequence: next = arr[-1] + (arr[-1] - arr[-2])"""
    decoded = [int(base64.b64decode(x)) for x in seq_array]
    if len(decoded) < 2:
        return decoded[-1] * 2
    return decoded[-1] + (decoded[-1] - decoded[-2])

def solve_hash_chain(start_hash, iterations):
    """Apply SHA256 iteratively"""
    result = start_hash
    for _ in range(iterations):
        result = hashlib.sha256(result.encode()).hexdigest()
    return result

def generate_canvas_fingerprint():
    """Generate a consistent canvas fingerprint"""
    # Simulated canvas rendering fingerprint (mimic toDataURL().slice(-50))
    # A real data URL is very long. We just need the last 50 chars.
    # The ending of a base64 png usually has alphanumeric and =
    return generate_random_string(50)

def get_webgl_info():
    """Simulate WebGL renderer info"""
    return {
        "vendor": "Google Inc. (NVIDIA)",
        "renderer": "ANGLE (NVIDIA GeForce GTX 1660 Ti Direct3D11 vs_5_0 ps_5_0)"
    }

def hash_credentials(username, email, password):
    """Hash credentials as per the original code"""
    # Special salt from obfuscated code
    salt = hashlib.md5(b"(9999dfhfdfdhdfsjhdfshjddhfdh5656)").digest()
    
    email_hash = hashlib.sha256(email.encode()).hexdigest()
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    combined = f"{email_hash}:{password_hash}:{salt.hex()}"
    combined_hash = hashlib.sha256(combined.encode()).hexdigest()
    
    return {
        "email_hash": email_hash,
        "password_hash": password_hash,
        "combined_hash": combined_hash
    }

def simulate_mouse_data():
    """Generate realistic mouse movement data"""
    mouse_data = []
    t = int(time.time() * 1000)
    for i in range(20):
        mouse_data.append({
            "x": random.randint(100, 800),
            "y": random.randint(100, 600),
            "t": t + i * random.randint(50, 200)
        })
    return mouse_data

def send_batch(session, op_type):
    """Send batch metrics"""
    try:
        session.post(
            f"{BASE_URL}/batch",
            json={"op": op_type, "t": int(time.time() * 1000)}
        )
    except:
        pass

def send_pulse(session):
    """Send session pulse"""
    try:
        session.get(f"{BASE_URL}/pulse")
    except:
        pass

def main():
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Content-Type': 'application/json',
        'Accept-Language': 'en-US,en;q=0.9',
        'Referer': 'http://51.195.24.179:8000/',
        'Origin': 'http://51.195.24.179:8000'
    })
    
    # User credentials
    username = f"user_{generate_random_string(8)}"
    email = f"{username}@test.com"
    password = generate_random_string(16)
    
    print("="*70)
    print("AUTOMATED REGISTRATION SCRIPT (UPDATED)")
    print("="*70)
    print(f"\n[*] Generated Credentials:")
    print(f"    Username: {username}")
    print(f"    Email: {email}")
    print(f"    Password: {password}")
    
    try:
        # Step 1: Initial handshake (fetch config)
        print("\n[1] Initiating handshake (/api/v1/init)...")
        resp = session.get(f"{BASE_URL}/api/v1/init")
        resp.raise_for_status()
        config = resp.json()
        
        # Parse configuration
        session_id = config.get("session_id")
        request_token = config.get("request_token")
        c1, c2, c3 = config["c1"], config["c2"], config["c3"]
        seq = config["seq"]
        hc_i = config.get("hc_i")
        iterations = config.get("flag", 1500) # 'flag' typically holds the iterations count in this challenge
        
        print(f"    ✓ Handshake successful")
        print(f"    ✓ Session ID: {session_id}")
        
        time.sleep(0.3)
        
        # Step 2: Solve math proof
        print("\n[2] Solving math proof...")
        math_proof = solve_math(c1, c2, c3)
        print(f"    ✓ Math proof: {math_proof}")
        
        # Step 3: Device Verification
        print("\n[3] Verifying device (/api/v1/device_check)...")
        webgl = get_webgl_info()
        canvas_fp = generate_canvas_fingerprint()
        
        device_payload = {
            "webgl_vendor": webgl["vendor"],
            "webgl_renderer": webgl["renderer"],
            "request_token": request_token,
            "math_proof": math_proof,
            "canvas_fingerprint": canvas_fp
        }
        
        resp = session.post(f"{BASE_URL}/api/v1/device_check", json=device_payload)
        resp.raise_for_status()
        device_result = resp.json()
        v_token = device_result.get("v_token")
        print(f"    ✓ Device verified")
        print(f"    ✓ v_token: {v_token[:20]}...")
        
        time.sleep(0.3)
        
        # Step 4: Solve sequence
        print("\n[4] Solving sequence proof...")
        seq_proof = solve_sequence(seq)
        print(f"    ✓ Sequence proof: {seq_proof}")

        # Step 5: Encrypted Payload for Security Verify
        print("\n[5] Submitting security verification (/api/v1/security_verify)...")
        user_payload = {
            "timestamp": int(time.time() * 1000),
            "user_hash": hashlib.sha256(username.encode()).hexdigest(),
            "nonce": generate_random_string(12),
            "session": session_id
        }
        encrypted_payload = encrypt_payload(user_payload)
        
        security_payload = {
            "payload": encrypted_payload,
            "seq_proof": seq_proof,
            "v_token": v_token
        }
        
        resp = session.post(f"{BASE_URL}/api/v1/security_verify", json=security_payload)
        resp.raise_for_status()
        print(f"    ✓ Security verification successful")
        
        time.sleep(0.4)
        
        # Step 6: Hash Chain Proof & Geo Validation
        print("\n[6] Computing hash chain & validating geo (/api/v1/geo_validate)...")
        hash_proof = solve_hash_chain(hc_i, iterations)
        
        geo_payload = {
            "country": "US",
            "timezone": "America/New_York",
            "currency": "USD",
            "hash_proof": hash_proof
        }
        
        resp = session.post(f"{BASE_URL}/api/v1/geo_validate", json=geo_payload)
        resp.raise_for_status()
        geo_result = resp.json()
        final_token = geo_result.get("final_token")
        print(f"    ✓ Geo validation successful")
        print(f"    ✓ final_token: {final_token[:20]}...")
        
        time.sleep(0.3)
        
        # Step 7: Final Registration
        print("\n[7] Completing registration (/api/v1/complete_registration)...")
        creds = hash_credentials(username, email, password)
        mouse_data = simulate_mouse_data()
        
        registration_payload = {
            "username": username,
            "email": email,
            "password": password,
            "email_hash": creds["email_hash"],
            "password_hash": creds["password_hash"],
            "credential_proof": creds["combined_hash"],
            "final_token": final_token,
            "mouse_data": mouse_data[:10],
            "session_id": session_id
        }
        
        resp = session.post(f"{BASE_URL}/api/v1/complete_registration", json=registration_payload)
        resp.raise_for_status()
        result = resp.json()
        
        # Success!
        print("\n" + "="*70)
        print("🎉 REGISTRATION SUCCESSFUL!")
        print("="*70)
        print(f"\n{result.get('message', 'Registration Complete')}")
        
        if 'flag' in result:
            print(f"\n🚩 FLAG: {result['flag']}")
        elif 'success' in result:
            print(f"\nResponse: {json.dumps(result, indent=2)}")
        
        print("\n" + "="*70)
        
    except requests.exceptions.HTTPError as e:
        print(f"\n❌ HTTP Error: {e}")
        if e.response is not None:
            print(f"Status Code: {e.response.status_code}")
            try:
                error_data = e.response.json()
                print(f"Error Response: {json.dumps(error_data, indent=2)}")
            except:
                print(f"Response Text: {e.response.text[:500]}")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()