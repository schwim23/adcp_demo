#!/usr/bin/env python3
"""
Get OAuth 2.0 Refresh Token for Google Ad Manager API

This script will:
1. Open a browser for you to authorize the app
2. Get an authorization code
3. Exchange it for a refresh token
4. Save the refresh token to your .env file
"""

import webbrowser
import requests
from urllib.parse import urlencode
from pathlib import Path
import os
from dotenv import load_dotenv

# Load existing .env
load_dotenv()

# OAuth configuration
CLIENT_ID = os.getenv("GAM_CLIENT_ID")
CLIENT_SECRET = os.getenv("GAM_CLIENT_SECRET")
REDIRECT_URI = "urn:ietf:wg:oauth:2.0:oob"
SCOPE = "https://www.googleapis.com/auth/dfp"

print("=" * 70)
print("  Google Ad Manager API - OAuth 2.0 Authorization")
print("=" * 70)
print()
print("This will open your browser to authorize the GAM MCP Server app.")
print("You'll need to:")
print("  1. Sign in with your Google account")
print("  2. Grant permissions to access Google Ad Manager")
print("  3. Copy the authorization code")
print("  4. Paste it back here")
print()

# Build authorization URL
auth_params = {
    "client_id": CLIENT_ID,
    "redirect_uri": REDIRECT_URI,
    "scope": SCOPE,
    "response_type": "code",
    "access_type": "offline",
    "prompt": "consent"
}

auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(auth_params)

print("Step 1: Opening browser for authorization...")
print()
print("If the browser doesn't open automatically, go to this URL:")
print(auth_url)
print()

# Open browser
try:
    webbrowser.open(auth_url)
    print("✓ Browser opened")
except Exception as e:
    print(f"Could not open browser: {e}")
    print("Please manually open the URL above")

print()
print("-" * 70)
print()
print("After authorizing, Google will show you an authorization code.")
print("It will look something like: 4/0AY0e-g7X...")
print()

# Get authorization code from user
auth_code = input("Paste the authorization code here: ").strip()

print()
print("Step 2: Exchanging authorization code for refresh token...")
print()

# Exchange code for tokens
token_url = "https://oauth2.googleapis.com/token"
token_data = {
    "code": auth_code,
    "client_id": CLIENT_ID,
    "client_secret": CLIENT_SECRET,
    "redirect_uri": REDIRECT_URI,
    "grant_type": "authorization_code"
}

try:
    response = requests.post(token_url, data=token_data)
    response.raise_for_status()
    tokens = response.json()

    if "refresh_token" in tokens:
        refresh_token = tokens["refresh_token"]
        print("✓ Success! Got refresh token")
        print()
        print("Step 3: Saving refresh token to .env file...")

        # Read current .env
        env_file = Path(".env")
        env_content = env_file.read_text()

        # Update refresh token
        if "GAM_REFRESH_TOKEN=" in env_content:
            # Replace the line
            lines = env_content.split('\n')
            new_lines = []
            for line in lines:
                if line.startswith("GAM_REFRESH_TOKEN="):
                    new_lines.append(f"GAM_REFRESH_TOKEN={refresh_token}")
                else:
                    new_lines.append(line)
            env_content = '\n'.join(new_lines)
        else:
            # Append to end
            env_content += f"\nGAM_REFRESH_TOKEN={refresh_token}\n"

        # Write back
        env_file.write_text(env_content)

        print("✓ Saved refresh token to .env")
        print()
        print("=" * 70)
        print("  🎉 Authentication Setup Complete!")
        print("=" * 70)
        print()
        print("Your refresh token has been saved and will be used to access")
        print("your Google Ad Manager account.")
        print()
        print("Next steps:")
        print("  1. Update the server code to use real GAM API calls")
        print("  2. Restart Claude Desktop to use the new credentials")
        print("  3. Test with your real GAM data!")
        print()

    else:
        print("✗ Error: No refresh token in response")
        print("Response:", tokens)
        print()
        print("This might mean:")
        print("  - You've already authorized this app before")
        print("  - Try revoking access and trying again")
        print("  - Go to: https://myaccount.google.com/permissions")

except requests.exceptions.HTTPError as e:
    print(f"✗ HTTP Error: {e}")
    print(f"Response: {response.text}")
    print()
    print("Common issues:")
    print("  - Invalid authorization code (they expire quickly!)")
    print("  - Client ID/Secret mismatch")
    print("  - Try the authorization flow again")
except Exception as e:
    print(f"✗ Error: {e}")
