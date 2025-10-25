INSERT INTO users (username, email, password_hash, is_active) VALUES
    ('alice', 'alice@example.com', 'scrypt:32768:8:1$YmKKwDQ9c8d1ZUqo$f8b8c5a7e6d4c3b2a1f0e9d8c7b6a5f4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f0e9d8c7b6a5f4e3d2c1b0', TRUE),
    ('bob', 'bob@example.com', 'scrypt:32768:8:1$YmKKwDQ9c8d1ZUqo$f8b8c5a7e6d4c3b2a1f0e9d8c7b6a5f4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f0e9d8c7b6a5f4e3d2c1b0', TRUE);

INSERT INTO oauth2_clients (client_id, client_secret, client_name, grant_types, redirect_uris, response_types, scope, token_endpoint_auth_method) VALUES
    ('web-client', 'web-secret', 'Web Application Client', 
     ARRAY['authorization_code', 'refresh_token'], 
     ARRAY['http://localhost:8002/callback', 'http://client-app:8002/callback', 'http://localhost:9999'], 
     ARRAY['code'], 
     'profile email', 
     'client_secret_post'),
    ('service-client', 'service-secret', 'Backend Service Client', 
     ARRAY['client_credentials'], 
     ARRAY[]::TEXT[], 
     ARRAY[]::TEXT[], 
     'read:api write:api', 
     'client_secret_post');
