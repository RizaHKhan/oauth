#!/bin/bash
set -e

echo "======================================"
echo "OAuth2 Scope Validation Test Suite"
echo "======================================"
echo

echo "Test 1: Client Credentials Token (read:api scope)"
echo "---------------------------------------------------"
CC_TOKEN=$(curl -s -X POST http://localhost:8000/token \
  -d "grant_type=client_credentials&client_id=service-client&client_secret=service-secret&scope=read:api" \
  | grep -oP '"access_token":"\K[^"]+')

echo -n "  /api/public (no scope required): "
STATUS=$(curl -s -o /dev/null -w '%{http_code}' http://localhost:8001/api/public -H "Authorization: Bearer $CC_TOKEN")
[ "$STATUS" = "200" ] && echo "✅ 200 OK" || echo "❌ $STATUS"

echo -n "  /api/email (email scope required): "
RESP=$(curl -s http://localhost:8001/api/email -H "Authorization: Bearer $CC_TOKEN")
echo "$RESP" | grep -q "Missing required scope: email" && echo "✅ 403 Forbidden" || echo "❌ Got: $RESP"

echo
echo "Test 2: User Token with 'profile email' scopes"
echo "---------------------------------------------------"

CODE_VERIFIER=$(openssl rand -base64 32 | tr -d '=' | tr '+/' '-_')
CODE_CHALLENGE=$(echo -n "$CODE_VERIFIER" | openssl dgst -binary -sha256 | openssl base64 | tr -d '=' | tr '+/' '-_')

COOKIES=$(mktemp)
curl -s -c $COOKIES 'http://localhost:8000/authorize?client_id=web-client&redirect_uri=http://localhost:8002/callback&scope=profile%20email&state=test&response_type=code&code_challenge='$CODE_CHALLENGE'&code_challenge_method=S256' > /dev/null
curl -s -b $COOKIES -c $COOKIES -X POST 'http://localhost:8000/login' -d 'username=alice&password=password123' > /dev/null
curl -s -b $COOKIES -c $COOKIES 'http://localhost:8000/authorize?client_id=web-client&redirect_uri=http://localhost:8002/callback&scope=profile%20email&state=test&response_type=code&code_challenge='$CODE_CHALLENGE'&code_challenge_method=S256' > /dev/null
CALLBACK=$(curl -s -i -b $COOKIES -X POST 'http://localhost:8000/consent' -d 'approve=true' | grep -i '^location:' | tr -d '\r' | cut -d' ' -f2)
CODE=$(echo $CALLBACK | grep -oP 'code=\K[^&]+')

USER_TOKEN_FULL=$(curl -s -X POST 'http://localhost:8000/token' \
  -d "grant_type=authorization_code&code=$CODE&redirect_uri=http://localhost:8002/callback&client_id=web-client&client_secret=web-secret&code_verifier=$CODE_VERIFIER" \
  | grep -oP '"access_token":"\K[^"]+')

echo -n "  /api/profile (profile scope): "
STATUS=$(curl -s -o /dev/null -w '%{http_code}' http://localhost:8001/api/profile -H "Authorization: Bearer $USER_TOKEN_FULL")
[ "$STATUS" = "200" ] && echo "✅ 200 OK" || echo "❌ $STATUS"

echo -n "  /api/email (email scope): "
STATUS=$(curl -s -o /dev/null -w '%{http_code}' http://localhost:8001/api/email -H "Authorization: Bearer $USER_TOKEN_FULL")
[ "$STATUS" = "200" ] && echo "✅ 200 OK" || echo "❌ $STATUS"

echo
echo "Test 3: User Token with 'profile' scope only"
echo "---------------------------------------------------"

CODE_VERIFIER=$(openssl rand -base64 32 | tr -d '=' | tr '+/' '-_')
CODE_CHALLENGE=$(echo -n "$CODE_VERIFIER" | openssl dgst -binary -sha256 | openssl base64 | tr -d '=' | tr '+/' '-_')

curl -s -c $COOKIES 'http://localhost:8000/authorize?client_id=web-client&redirect_uri=http://localhost:8002/callback&scope=profile&state=test2&response_type=code&code_challenge='$CODE_CHALLENGE'&code_challenge_method=S256' > /dev/null
curl -s -b $COOKIES -c $COOKIES -X POST 'http://localhost:8000/login' -d 'username=alice&password=password123' > /dev/null
curl -s -b $COOKIES -c $COOKIES 'http://localhost:8000/authorize?client_id=web-client&redirect_uri=http://localhost:8002/callback&scope=profile&state=test2&response_type=code&code_challenge='$CODE_CHALLENGE'&code_challenge_method=S256' > /dev/null
CALLBACK=$(curl -s -i -b $COOKIES -X POST 'http://localhost:8000/consent' -d 'approve=true' | grep -i '^location:' | tr -d '\r' | cut -d' ' -f2)
CODE=$(echo $CALLBACK | grep -oP 'code=\K[^&]+')

USER_TOKEN_PROFILE=$(curl -s -X POST 'http://localhost:8000/token' \
  -d "grant_type=authorization_code&code=$CODE&redirect_uri=http://localhost:8002/callback&client_id=web-client&client_secret=web-secret&code_verifier=$CODE_VERIFIER" \
  | grep -oP '"access_token":"\K[^"]+')

echo -n "  /api/profile (profile scope): "
STATUS=$(curl -s -o /dev/null -w '%{http_code}' http://localhost:8001/api/profile -H "Authorization: Bearer $USER_TOKEN_PROFILE")
[ "$STATUS" = "200" ] && echo "✅ 200 OK" || echo "❌ $STATUS"

echo -n "  /api/email (email scope required): "
RESP=$(curl -s http://localhost:8001/api/email -H "Authorization: Bearer $USER_TOKEN_PROFILE")
echo "$RESP" | grep -q "Missing required scope: email" && echo "✅ 403 Forbidden" || echo "❌ Got: $RESP"

rm -f $COOKIES

echo
echo "======================================"
echo "All Tests Complete!"
echo "======================================"
