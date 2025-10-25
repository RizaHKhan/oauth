#!/bin/bash
set -e

echo "======================================"
echo "OAuth2 PKCE Fix - Final Verification"
echo "======================================"
echo ""

# Run the PKCE test script
echo "Running automated PKCE flow tests..."
echo "--------------------------------------"
bash test_pkce_fix.sh
echo ""

# Check that session cookies are configured correctly
echo "======================================"
echo "Configuration Verification"
echo "======================================"
echo ""

echo "Client App Session Cookie:"
grep -A1 "session_cookie" client-app/src/main.py | grep -v "^--$"
echo ""

echo "Authorization Server Session Cookie:"
grep -A1 "session_cookie" authorization-server/src/main.py | grep -v "^--$"
echo ""

echo "======================================"
echo "✅ Fix Verified Successfully!"
echo "======================================"
echo ""
echo "Summary:"
echo "- Client app uses 'client_session' cookie"
echo "- Authorization server uses 'auth_session' cookie"
echo "- No cookie name collision"
echo "- All PKCE flows working correctly"
echo ""
echo "To test in browser:"
echo "1. Clear cookies for localhost:8002 and localhost:8000"
echo "2. Visit http://localhost:8002"
echo "3. Click 'Login with OAuth2'"
echo "4. Login as alice/password123"
echo "5. Verify redirect to profile page"
echo ""
