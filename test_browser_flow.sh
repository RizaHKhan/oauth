#!/bin/bash

echo "=== Testing OAuth2 Authorization Code Flow (Browser Simulation) ==="
echo ""

# Step 1: Client app initiates login
echo "Step 1: Initiating login at client app..."
RESPONSE=$(curl -i -s -L -c cookies.txt -b cookies.txt \
  "http://localhost:8002/login" 2>&1)

# Extract redirect to authorization server
AUTH_URL=$(echo "$RESPONSE" | grep -i "location:" | tail -1 | sed 's/location: //i' | tr -d '\r')
echo "Redirected to: $AUTH_URL"
echo ""

# Check cookies after /login
echo "Cookies after /login:"
cat cookies.txt | grep -v "^#"
echo ""

# Step 2: Follow redirect to auth server
echo "Step 2: Accessing authorization server..."
RESPONSE=$(curl -i -s -L -c cookies.txt -b cookies.txt \
  "$AUTH_URL" 2>&1)

# Should get login form
echo "Got login page" 
echo ""

# Step 3: Submit login
echo "Step 3: Logging in as alice..."
RESPONSE=$(curl -i -s -L -c cookies.txt -b cookies.txt \
  -X POST \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice&password=password123" \
  "http://localhost:8000/login?$(echo $AUTH_URL | cut -d'?' -f2)" 2>&1)

echo "Cookies after auth server login:"
cat cookies.txt | grep -v "^#"
echo ""

# Step 4: Get consent page and auto-approve
CONSENT_FORM=$(echo "$RESPONSE" | grep -o 'action="[^"]*consent[^"]*"' | sed 's/action="//;s/"//')
if [ -z "$CONSENT_FORM" ]; then
    CONSENT_FORM="http://localhost:8000/consent"
fi

echo "Step 4: Granting consent..."
RESPONSE=$(curl -i -s -L -c cookies.txt -b cookies.txt \
  -X POST \
  -H "Content-Type: application/x-www-form-urlencoded" \
  "$CONSENT_FORM" 2>&1)

# Extract callback URL with authorization code
CALLBACK_URL=$(echo "$RESPONSE" | grep -i "location:.*callback" | tail -1 | sed 's/location: //i' | tr -d '\r')
echo "Callback URL: $CALLBACK_URL"
echo ""

echo "Final cookies before callback:"
cat cookies.txt | grep -v "^#"
echo ""

# Step 5: Follow callback
echo "Step 5: Following callback to exchange code for token..."
RESPONSE=$(curl -i -s -L -c cookies.txt -b cookies.txt \
  "$CALLBACK_URL" 2>&1)

# Check if we got redirected to profile (success) or error page
if echo "$RESPONSE" | grep -q "Profile"; then
    echo "✅ SUCCESS: User logged in and redirected to profile page"
else
    echo "❌ FAILED: Did not reach profile page"
    echo "Response snippet:"
    echo "$RESPONSE" | grep -A5 "HTTP/"
fi

rm -f cookies.txt
