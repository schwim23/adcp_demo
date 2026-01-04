#!/usr/bin/env python3
"""
Google Ad Manager API Authentication Setup Helper

This script helps you set up authentication for the Google Ad Manager API.
It will guide you through:
1. Getting your Network Code from GAM
2. Setting up a Google Cloud project
3. Enabling the Ad Manager API
4. Creating OAuth 2.0 credentials
5. Getting a refresh token
"""

import os
import sys
from pathlib import Path


def print_section(title):
    """Print a formatted section header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60 + "\n")


def get_network_code_instructions():
    """Show instructions for getting GAM Network Code."""
    print_section("Step 1: Get Your GAM Network Code")

    print("""
Your Network Code is a unique identifier for your GAM account.

To find it:
1. Log in to Google Ad Manager: https://admanager.google.com
2. Click on 'Admin' in the left sidebar
3. Click on 'Global settings'
4. Look for 'Network code' - it's an 8-9 digit number

Example: 12345678
""")

    network_code = input("Enter your GAM Network Code: ").strip()
    return network_code


def google_cloud_setup_instructions():
    """Show instructions for Google Cloud Console setup."""
    print_section("Step 2: Set Up Google Cloud Project")

    print("""
You need to create a Google Cloud project and enable the Ad Manager API.

Follow these steps:

1. Go to Google Cloud Console:
   https://console.cloud.google.com/

2. Create a new project (or select existing):
   - Click 'Select a project' at the top
   - Click 'NEW PROJECT'
   - Name it (e.g., 'adcp-demo')
   - Click 'CREATE'

3. Enable the Google Ad Manager API:
   - Go to: https://console.cloud.google.com/apis/library
   - Search for "Ad Manager API"
   - Click on it and click 'ENABLE'

4. Create OAuth 2.0 credentials:
   - Go to: https://console.cloud.google.com/apis/credentials
   - Click 'CREATE CREDENTIALS' → 'OAuth client ID'
   - If prompted, configure the OAuth consent screen:
     * User Type: External
     * App name: GAM MCP Server
     * User support email: your email
     * Developer contact: your email
     * Click 'SAVE AND CONTINUE' through the steps
   - Back to Create OAuth client ID:
     * Application type: Desktop app
     * Name: GAM MCP Desktop Client
     * Click 'CREATE'
   - Download the credentials JSON file
   - Note your Client ID and Client Secret

Press Enter when you've completed these steps...
""")
    input()

    client_id = input("Enter your OAuth Client ID: ").strip()
    client_secret = input("Enter your OAuth Client Secret: ").strip()

    return client_id, client_secret


def get_refresh_token_instructions(client_id, client_secret):
    """Show instructions for getting a refresh token."""
    print_section("Step 3: Get Refresh Token")

    print(f"""
Now we need to get a refresh token using OAuth 2.0.

We'll use a helper script to do this. Here's what will happen:
1. A browser window will open
2. Sign in with your Google account that has GAM access
3. Grant permissions
4. You'll get a code to paste back here
5. We'll exchange it for a refresh token

The OAuth scope we'll request is:
- https://www.googleapis.com/auth/dfp (Ad Manager API)

Starting OAuth flow...
""")

    # Create a simple OAuth flow script
    oauth_script = f'''
import webbrowser
from urllib.parse import urlencode

# OAuth configuration
client_id = "{client_id}"
redirect_uri = "urn:ietf:wg:oauth:2.0:oob"
scope = "https://www.googleapis.com/auth/dfp"

# Build authorization URL
auth_params = {{
    "client_id": client_id,
    "redirect_uri": redirect_uri,
    "scope": scope,
    "response_type": "code",
    "access_type": "offline",
    "prompt": "consent"
}}

auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(auth_params)

print("Opening browser for authorization...")
print(f"If it doesn't open automatically, go to:\\n{{auth_url}}\\n")

webbrowser.open(auth_url)

print("After authorizing, you'll get an authorization code.")
auth_code = input("Paste the authorization code here: ").strip()

# Exchange code for refresh token
import requests

token_url = "https://oauth2.googleapis.com/token"
token_data = {{
    "code": auth_code,
    "client_id": client_id,
    "client_secret": "{client_secret}",
    "redirect_uri": redirect_uri,
    "grant_type": "authorization_code"
}}

response = requests.post(token_url, data=token_data)
tokens = response.json()

if "refresh_token" in tokens:
    print("\\n✓ Success! Your refresh token:")
    print(tokens["refresh_token"])
    print("\\nSave this token - you'll need it for the .env file")
else:
    print("\\n✗ Error getting refresh token:")
    print(tokens)
'''

    # Write the OAuth script
    oauth_file = Path("get_refresh_token.py")
    oauth_file.write_text(oauth_script)

    print(f"OAuth helper script created: {oauth_file}")
    print("\nRun it with: python get_refresh_token.py")
    print("\nOr press Enter to run it now...")

    choice = input().strip().lower()

    refresh_token = None
    if choice == "" or choice == "y":
        try:
            os.system("python get_refresh_token.py")
        except Exception as e:
            print(f"Error running OAuth script: {e}")

    if not refresh_token:
        refresh_token = input("\nEnter your refresh token: ").strip()

    return refresh_token


def create_env_file(network_code, client_id, client_secret, refresh_token):
    """Create the .env file with credentials."""
    print_section("Step 4: Creating .env File")

    env_content = f"""# Google Ad Manager Configuration
GAM_NETWORK_CODE={network_code}
GAM_API_VERSION=v202311

# Google Ad Manager API Authentication (OAuth 2.0)
GAM_APPLICATION_NAME=GAM-MCP-Server
GAM_CLIENT_ID={client_id}
GAM_CLIENT_SECRET={client_secret}
GAM_REFRESH_TOKEN={refresh_token}
"""

    env_file = Path(".env")
    env_file.write_text(env_content)

    print(f"✓ Created {env_file}")
    print("\nYour credentials have been saved securely.")
    print("Note: .env is in .gitignore so it won't be committed to Git")


def create_googleads_yaml(network_code, client_id, client_secret, refresh_token):
    """Create googleads.yaml configuration file."""
    print_section("Step 5: Creating googleads.yaml")

    yaml_content = f"""# Google Ad Manager API Configuration
ad_manager:
  application_name: GAM-MCP-Server
  network_code: {network_code}

  # OAuth 2.0 credentials
  client_id: {client_id}
  client_secret: {client_secret}
  refresh_token: {refresh_token}
"""

    yaml_file = Path("googleads.yaml")
    yaml_file.write_text(yaml_content)

    print(f"✓ Created {yaml_file}")
    print("\nThis file is used by the googleads Python library.")


def test_connection():
    """Offer to test the connection."""
    print_section("Step 6: Test Connection")

    print("""
Would you like to test the connection to GAM now?

This will make a simple API call to verify your credentials work.
""")

    choice = input("Test connection? (y/n): ").strip().lower()

    if choice == "y":
        print("\nTesting connection...")
        # We'll implement this later when we add real API calls
        print("Connection test will be implemented once we add real API calls.")
        print("For now, you can test with the MCP Inspector.")


def show_next_steps():
    """Show what to do next."""
    print_section("Setup Complete!")

    print("""
Your Google Ad Manager API is now configured!

Next steps:

1. Test the MCP server with Inspector:
   npx @modelcontextprotocol/inspector python server.py

2. Configure Claude Desktop:
   Edit: ~/Library/Application Support/Claude/claude_desktop_config.json

   Add:
   {
     "mcpServers": {
       "google-ad-manager": {
         "command": "python",
         "args": ["/Users/mikeschwimmer/adcp_demo/server.py"]
       }
     }
   }

3. Restart Claude Desktop and look for the hammer icon

4. Try asking Claude:
   - "Show me my GAM inventory"
   - "What orders are currently running?"

Happy advertising! 🎯
""")


def main():
    """Run the authentication setup wizard."""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║        Google Ad Manager MCP Server Setup Wizard            ║
║                                                              ║
║  This wizard will help you configure authentication for     ║
║  the Google Ad Manager API.                                 ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")

    try:
        # Step 1: Get Network Code
        network_code = get_network_code_instructions()

        # Step 2: Google Cloud setup
        client_id, client_secret = google_cloud_setup_instructions()

        # Step 3: Get refresh token
        refresh_token = get_refresh_token_instructions(client_id, client_secret)

        # Step 4 & 5: Create config files
        create_env_file(network_code, client_id, client_secret, refresh_token)
        create_googleads_yaml(network_code, client_id, client_secret, refresh_token)

        # Step 6: Test connection (optional)
        test_connection()

        # Show next steps
        show_next_steps()

    except KeyboardInterrupt:
        print("\n\nSetup cancelled.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError during setup: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
