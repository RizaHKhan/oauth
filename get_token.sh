#!/bin/bash

echo "=========================================="
echo "Manual OAuth2 Token Acquisition"
echo "=========================================="
echo

CODE_VERIFIER=$(openssl rand -base64 32 | tr -d '=' | tr '+/' '-_')
CODE_CHALLENGE=$(echo -n "$CODE_VERIFIER" | openssl dgst -binary -sha256 | openssl base64 | tr -d '=' | tr '+/' '-_')

COOKIES=$(mktemp)
trap "rm -f $COOKIES" EXIT

echo "Step 1: Initiating OAuth flow..."
curl -s -c $COOKIES "http://localhost:8000/authorize?client_id=web-client&redirect_uri=http://localhost:8002/callback&scope=profile%20email&state=cli-flow&response_type=code&code_challenge=$CODE_CHALLENGE&code_challenge_method=S256" > /dev/null

echo "Step 2: Logging in as alice..."
curl -s -b $COOKIES -c $COOKIES -X POST 'http://localhost:8000/login' -d 'username=alice&password=password123' > /dev/null

echo "Step 3: Re-requesting authorization..."
curl -s -b $COOKIES -c $COOKIES "http://localhost:8000/authorize?client_id=web-client&redirect_uri=http://localhost:8002/callback&scope=profile%20email&state=cli-flow&response_type=code&code_challenge=$CODE_CHALLENGE&code_challenge_method=S256" > /dev/null

echo "Step 4: Granting consent..."
CALLBACK=$(curl -s -i -b $COOKIES -X POST 'http://localhost:8000/consent' \
    -d "action=approve" \
    -d "client_id=web-client" \
    -d "redirect_uri=http://localhost:8002/callback" \
    -d "scope=profile email" \
    -d "state=cli-flow" \
    -d "code_challenge=$CODE_CHALLENGE" \
    -d "code_challenge_method=S256" \
    | grep -i '^location:' | tr -d '\r' | cut -d' ' -f2)

AUTH_CODE=$(echo "$CALLBACK" | grep -oP 'code=\K[^&]+')

if [ -z "$AUTH_CODE" ]; then
    echo "❌ Failed to get authorization code"
    exit 1
fi

echo "✅ Authorization code: ${AUTH_CODE:0:30}..."
echo

echo "Step 5: Exchanging code for token..."
TOKEN_RESPONSE=$(curl -s -X POST 'http://localhost:8000/token' \
  -d "grant_type=authorization_code" \
  -d "code=$AUTH_CODE" \
  -d "redirect_uri=http://localhost:8002/callback" \
  -d "client_id=web-client" \
  -d "client_secret=web-secret" \
  -d "code_verifier=$CODE_VERIFIER")

if echo "$TOKEN_RESPONSE" | grep -q "access_token"; then
    echo "✅ Token acquired successfully!"
    echo
    echo "=========================================="
    echo "TOKEN RESPONSE:"
    echo "=========================================="
    echo "$TOKEN_RESPONSE" | jq -r '.'
    echo
    
    ACCESS_TOKEN=$(echo "$TOKEN_RESPONSE" | jq -r '.access_token')
    
    echo "=========================================="
    echo "TESTING ACCESS TOKEN:"
    echo "=========================================="
    echo
    
    echo "Calling /api/profile:"
    curl -s http://localhost:8001/api/profile -H "Authorization: Bearer $ACCESS_TOKEN" | jq -r '.'
    echo
    
    echo "Calling /api/email:"
    curl -s http://localhost:8001/api/email -H "Authorization: Bearer $ACCESS_TOKEN" | jq -r '.'
    echo
    
    echo "=========================================="
    echo "Save this token for manual testing:"
    echo "=========================================="
    echo "export ACCESS_TOKEN='$ACCESS_TOKEN'"
    
else
    echo "❌ Token exchange failed:"
    echo "$TOKEN_RESPONSE"
    exit 1
fi

rm -f $COOKIES
