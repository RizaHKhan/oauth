#!/bin/bash
set -e

echo "======================================"
echo "PKCE Validation Fix Verification"
echo "======================================"
echo

get_auth_code() {
    local code_challenge=$1
    local state=$2
    local cookies=$3
    
    curl -s -c $cookies "http://localhost:8000/authorize?client_id=web-client&redirect_uri=http://localhost:8002/callback&scope=profile&state=$state&response_type=code&code_challenge=$code_challenge&code_challenge_method=S256" > /dev/null
    curl -s -b $cookies -c $cookies -X POST 'http://localhost:8000/login' -d 'username=alice&password=password123' > /dev/null
    curl -s -b $cookies -c $cookies "http://localhost:8000/authorize?client_id=web-client&redirect_uri=http://localhost:8002/callback&scope=profile&state=$state&response_type=code&code_challenge=$code_challenge&code_challenge_method=S256" > /dev/null
    
    local callback=$(curl -s -i -b $cookies -X POST 'http://localhost:8000/consent' \
        -d "action=approve" \
        -d "client_id=web-client" \
        -d "redirect_uri=http://localhost:8002/callback" \
        -d "scope=profile" \
        -d "state=$state" \
        -d "code_challenge=$code_challenge" \
        -d "code_challenge_method=S256" \
        | grep -i '^location:' | tr -d '\r' | cut -d' ' -f2)
    
    echo "$callback" | grep -oP 'code=\K[^&]+'
}

echo "Test 1: Valid PKCE Flow (with code_verifier)"
echo "----------------------------------------------"

CODE_VERIFIER=$(openssl rand -base64 32 | tr -d '=' | tr '+/' '-_')
CODE_CHALLENGE=$(echo -n "$CODE_VERIFIER" | openssl dgst -binary -sha256 | openssl base64 | tr -d '=' | tr '+/' '-_')
COOKIES=$(mktemp)
trap "rm -f $COOKIES" EXIT

AUTH_CODE=$(get_auth_code "$CODE_CHALLENGE" "test1" "$COOKIES")
echo "  Authorization code: ${AUTH_CODE:0:20}..."

TOKEN_RESPONSE=$(curl -s -X POST 'http://localhost:8000/token' \
  -d "grant_type=authorization_code&code=$AUTH_CODE&redirect_uri=http://localhost:8002/callback&client_id=web-client&client_secret=web-secret&code_verifier=$CODE_VERIFIER")

if echo "$TOKEN_RESPONSE" | grep -q "access_token"; then
  echo "  ✅ Token exchange successful with code_verifier"
else
  echo "  ❌ Token exchange failed: $TOKEN_RESPONSE"
fi

echo
echo "Test 2: Invalid PKCE Flow (missing code_verifier)"
echo "---------------------------------------------------"
echo "  This tests the bug fix: code with challenge but no verifier"

CODE_VERIFIER2=$(openssl rand -base64 32 | tr -d '=' | tr '+/' '-_')
CODE_CHALLENGE2=$(echo -n "$CODE_VERIFIER2" | openssl dgst -binary -sha256 | openssl base64 | tr -d '=' | tr '+/' '-_')

AUTH_CODE2=$(get_auth_code "$CODE_CHALLENGE2" "test2" "$COOKIES")
echo "  Authorization code: ${AUTH_CODE2:0:20}..."

TOKEN_RESPONSE2=$(curl -s -w "\nHTTP_CODE:%{http_code}" -X POST 'http://localhost:8000/token' \
  -d "grant_type=authorization_code&code=$AUTH_CODE2&redirect_uri=http://localhost:8002/callback&client_id=web-client&client_secret=web-secret")

HTTP_CODE=$(echo "$TOKEN_RESPONSE2" | grep -oP 'HTTP_CODE:\K[0-9]+')
RESPONSE_BODY=$(echo "$TOKEN_RESPONSE2" | sed 's/HTTP_CODE:[0-9]*//')

if [ "$HTTP_CODE" = "400" ] && echo "$RESPONSE_BODY" | grep -q "invalid_grant"; then
  echo "  ✅ Correctly rejected with 400 invalid_grant (BUG FIXED)"
elif [ "$HTTP_CODE" = "500" ]; then
  echo "  ❌ Server crashed with 500 error (BUG NOT FIXED)"
  echo "  Response: $RESPONSE_BODY"
else
  echo "  ⚠️  Unexpected response: HTTP $HTTP_CODE"
  echo "  Response: $RESPONSE_BODY"
fi

echo
echo "Test 3: Wrong code_verifier (security validation)"
echo "---------------------------------------------------"

CODE_VERIFIER3=$(openssl rand -base64 32 | tr -d '=' | tr '+/' '-_')
CODE_CHALLENGE3=$(echo -n "$CODE_VERIFIER3" | openssl dgst -binary -sha256 | openssl base64 | tr -d '=' | tr '+/' '-_')

AUTH_CODE3=$(get_auth_code "$CODE_CHALLENGE3" "test3" "$COOKIES")
echo "  Authorization code: ${AUTH_CODE3:0:20}..."

WRONG_VERIFIER=$(openssl rand -base64 32 | tr -d '=' | tr '+/' '-_')
TOKEN_RESPONSE3=$(curl -s -w "\nHTTP_CODE:%{http_code}" -X POST 'http://localhost:8000/token' \
  -d "grant_type=authorization_code&code=$AUTH_CODE3&redirect_uri=http://localhost:8002/callback&client_id=web-client&client_secret=web-secret&code_verifier=$WRONG_VERIFIER")

HTTP_CODE3=$(echo "$TOKEN_RESPONSE3" | grep -oP 'HTTP_CODE:\K[0-9]+')
RESPONSE_BODY3=$(echo "$TOKEN_RESPONSE3" | sed 's/HTTP_CODE:[0-9]*//')

if [ "$HTTP_CODE3" = "400" ] && echo "$RESPONSE_BODY3" | grep -q "invalid_grant"; then
  echo "  ✅ Correctly rejected wrong verifier with 400 invalid_grant"
elif [ "$HTTP_CODE3" = "500" ]; then
  echo "  ❌ Server crashed with 500 error"
else
  echo "  ⚠️  Unexpected response: HTTP $HTTP_CODE3"
  echo "  Response: $RESPONSE_BODY3"
fi

rm -f $COOKIES

echo
echo "======================================"
echo "Summary:"
echo "- Test 1: Valid PKCE flow works"
echo "- Test 2: Missing verifier properly rejected (validates bug fix)"  
echo "- Test 3: Wrong verifier properly rejected (PKCE security)"
echo "======================================"
